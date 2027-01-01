#ifndef FILM_INCLUDED
#define FILM_INCLUDED
#include "UnityCG.cginc"

sampler2D _ShadowMap, _Env;
float4 _LightPos, _LightColor, _SpotDir, _ShadowInfo, _EnvPower, _Bounce, _Eye;
float4x4 _ShadowVP;
float _LightSpec, _LightEnv, _Now;

// ---- a hose: the mesh is a straight tube along z from 0 to 1, bent over four points ----
float _Tube;
float4 _P0, _P1, _P2, _P3;   // w of P0 = a thickness for the whole tube, w of P1 = turn in radians

struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 ex : TEXCOORD1; };
struct v2f { float4 pos : SV_POSITION; float3 wpos : TEXCOORD0; float3 opos : TEXCOORD1; float3 n : TEXCOORD2; float2 uv : TEXCOORD3; float4 ex : TEXCOORD4; float3 on : TEXCOORD5; };

void Bend(inout float3 p, inout float3 n)
{
    float t = saturate(p.z), k = 1 - t;
    float3 at = k * k * k * _P0.xyz + 3 * k * k * t * _P1.xyz + 3 * k * t * t * _P2.xyz + t * t * t * _P3.xyz;
    float3 along = normalize(k * k * (_P1.xyz - _P0.xyz) + 2 * k * t * (_P2.xyz - _P1.xyz) + t * t * (_P3.xyz - _P2.xyz) + 1e-6);
    // The side is carried along from the start, so that the tube doesn't wring
    float3 first = normalize(_P1.xyz - _P0.xyz + 1e-6);
    float3 ref = abs(first.z) < .9 ? float3(0, 0, 1) : float3(1, 0, 0);
    float3 side = normalize(cross(first, ref));
    float3 axis = cross(first, along);
    float c = dot(first, along);
    side = side * c + cross(axis, side) + axis * dot(axis, side) / max(1 + c, .05);
    side = normalize(side - along * dot(side, along));
    float3 up = cross(along, side);
    float s, co; sincos(_P1.w, s, co);
    float3 a = side * co + up * s, b = up * co - side * s;
    float fat = _P0.w > 0 ? _P0.w : 1;
    p = at + (a * p.x + b * p.y) * fat;
    n = normalize(a * n.x + b * n.y + along * n.z);
}

// ---- soft bodies: lean and squash from the feet up ----
float4 _Lean;   // xyz = how far a point one metre up moves aside, w = where the bending starts

void Place(appdata v, out float3 wpos, out float3 wn)
{
    float3 p = v.vertex.xyz, n = v.normal;
    if (_Tube > .5) { Bend(p, n); wpos = p; wn = n; return; }
    if (dot(_Lean.xyz, _Lean.xyz) > 0)
    {
        float h = max(p.y - _Lean.w, 0);
        p += float3(_Lean.x, 0, _Lean.z) * h * h;
        n = normalize(n - float3(0, dot(n, float3(_Lean.x, 0, _Lean.z)) * 2 * h, 0));
    }
    wpos = mul(unity_ObjectToWorld, float4(p, 1)).xyz;
    // Also right when something is squashed
    float3x3 m = (float3x3)unity_ObjectToWorld;
    float3 r0 = cross(m[1], m[2]), r1 = cross(m[2], m[0]), r2 = cross(m[0], m[1]);
    wn = normalize(float3(dot(r0, n), dot(r1, n), dot(r2, n)) * sign(dot(m[0], r0)));
}

v2f Vertex(appdata v)
{
    v2f o;
    Place(v, o.wpos, o.n);
    o.opos = v.vertex.xyz; o.on = v.normal; o.uv = v.uv; o.ex = v.ex;
    o.pos = mul(UNITY_MATRIX_VP, float4(o.wpos, 1));
    return o;
}

float LightDepth(float3 p) { return _LightPos.w > .5 ? distance(p, _LightPos.xyz) : -dot(p, _LightPos.xyz); }

struct v2s { float4 pos : SV_POSITION; float3 wpos : TEXCOORD0; };
v2s ShadowVertex(appdata v)
{
    v2s o; float3 n;
    Place(v, o.wpos, n);
    o.pos = mul(UNITY_MATRIX_VP, float4(o.wpos, 1));
    return o;
}
float4 ShadowFragment(v2s i) : SV_Target { return LightDepth(i.wpos); }

float Hash(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.x + p.y) * p.z); }
// A soft shadow is a stack of hard ones, one for every place of the light. Each of them is blurred by the gap between two
// neighbouring places, so that the edges flow together: _ShadowInfo.z is that gap for a thing one metre away.
float Shadow(float3 p, float3 n, float3 L)
{
    float d = LightDepth(p);
    bool lamp = _LightPos.w > .5;
    float texel = lamp ? d * 2.86 * _ShadowInfo.y : _ShadowInfo.x;
    float slope = 1 - saturate(dot(n, L));
    p += n * texel * (1.2 + 2.2 * slope);
    float4 c = mul(_ShadowVP, float4(p, 1));
    c.xyz /= c.w;
    float2 uv = float2(c.x * .5 + .5, .5 - c.y * .5);
    if (any(uv < 0) || any(uv > 1) || (lamp && c.w < 0)) return 1;
    d = LightDepth(p) - texel * (.6 + 1.2 * slope);
    float3 X = normalize(_ShadowVP[0].xyz), Y = -normalize(_ShadowVP[1].xyz);
    float2 deeper = float2(dot(n, X), dot(n, Y)) / max(abs(dot(n, L)), .12);
    float per = _ShadowInfo.y / max(texel, 1e-6), gap = _ShadowInfo.z, away = 0, hits = 0, lit = 0;
    float spin = Hash(p * 713.1 + _ShadowInfo.w * 7.77) * 6.2831853, reach = lamp ? .03 : min(gap, .12);
    [unroll] for (int i = 0; i < 5; i++)
    {
        float a = spin + i * 2.399963, r = reach * sqrt((i + .3) / 5); float2 o = float2(cos(a), sin(a)) * r;
        float z = tex2Dlod(_ShadowMap, float4(uv + o * per, 0, 0)).r, limit = d + clamp(dot(o, deeper), -2.5 * r, 2.5 * r) - r * .12;
        if (z < limit) { away += limit - z; hits++; }
    }
    if (hits < .5) return 1;
    away /= hits;
    float wide = clamp(lamp ? gap * away / max(d - away, .05) : gap * away, texel * .9, .12);
    [unroll] for (int k = 0; k < 6; k++)
    {
        float a = spin * 1.7 + 1 + k * 2.399963, r = wide * sqrt((k + .5) / 6); float2 o = float2(cos(a), sin(a)) * r;
        lit += step(d + clamp(dot(o, deeper), -2.5 * r, 2.5 * r) - r * .12, tex2Dlod(_ShadowMap, float4(uv + o * per, 0, 0)).r);
    }
    return lit / 6;
}

// ---- noise ----
float3 Hash3(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
float Noise(float3 p)
{
    float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(lerp(Hash(i), Hash(i + float3(1, 0, 0)), f.x), lerp(Hash(i + float3(0, 1, 0)), Hash(i + float3(1, 1, 0)), f.x), f.y),
                lerp(lerp(Hash(i + float3(0, 0, 1)), Hash(i + float3(1, 0, 1)), f.x), lerp(Hash(i + float3(0, 1, 1)), Hash(i + 1), f.x), f.y), f.z);
}
float Fbm(float3 p) { return Noise(p) * .5 + Noise(p * 2.03 + 7.1) * .25 + Noise(p * 4.1 + 3.7) * .125 + Noise(p * 8.3 + 1.9) * .0625 + .03; }
float2 Cells(float3 p)
{
    float3 i = floor(p), f = frac(p); float a = 9, b = 9;
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
    {
        float3 g = float3(x, y, z), r = g + Hash3(i + g) - f; float d = dot(r, r);
        if (d < a) { b = a; a = d; } else if (d < b) b = d;
    }
    return sqrt(float2(a, b));
}

// ---- light on a surface ----
struct Surf { float3 color, n, ng, glow; float rough, metal, sheen, skin, occlusion, spec; };

float3 Env(float3 r, float rough)
{
    float2 uv = float2(atan2(r.x, r.z) * .15915494 + .5, acos(clamp(r.y, -1, 1)) * .31830989);
    return tex2Dlod(_Env, float4(uv.x, 1 - uv.y, 0, sqrt(saturate(rough)) * 5.2)).rgb;
}

float3 Shade(Surf s, float3 p)
{
    float3 V = normalize(_Eye.xyz - p), n = s.n, L, C = _LightColor.rgb;
    if (_LightPos.w > .5)
    {
        float3 to = _LightPos.xyz - p; float d2 = dot(to, to);
        L = to / sqrt(d2);
        C *= smoothstep(_SpotDir.w, lerp(_SpotDir.w, 1, .35), dot(-L, _SpotDir.xyz)) / max(d2, .01);
    }
    else L = _LightPos.xyz;
    float nl = dot(n, L), soft = Shadow(p, s.ng, L), vis = soft * smoothstep(-.12, .10, dot(s.ng, L));
    float3 wrap = float3(.52, .34, .28) * s.skin * .62;
    float3 d = lerp(saturate(nl) * vis, saturate((nl + wrap) / ((1 + wrap) * (1 + wrap))) * lerp(vis, soft, .7), saturate(s.skin * 1.2));
    float3 color = s.color * (1 - s.metal) * C * d;

    float nv = saturate(dot(n, V)) + 1e-4;
    float3 f0 = lerp(.04 * s.spec, s.color, s.metal);
    float edge = 1 - nv; float edge5 = edge * edge; edge5 *= edge5 * edge;
    if (_LightSpec > 0 && nl > 0)
    {
        float a = max(s.rough * s.rough, .045), a2 = a * a;
        float3 H = normalize(L + V);
        float nh = saturate(dot(n, H)), lh = saturate(dot(L, H));
        float q = nh * nh * (a2 - 1) + 1, D = a2 / (q * q);
        float k = a * .5, G = .25 / ((nl * (1 - k) + k) * (nv * (1 - k) + k));
        float f = 1 - lh; f = f * f * f * f * f;
        color += min(D * G, 60) * (f0 + (1 - f0) * f * (1 - s.rough * .6)) * C * nl * vis * _LightSpec;
    }
    color += s.sheen * lerp(s.color, 1, .25) * edge * edge * edge * C * (nl * .5 + .5) * vis;

    // Mirrors: what stands around the set. Only counted with the light from all around, so that corners stay dark
    float3 r = reflect(-V, n);
    float4 kk = s.rough * float4(-1, -.0275, -.572, .022) + float4(1, .0425, 1.04, -.04);
    float a004 = min(kk.x * kk.x, exp2(-9.28 * nv)) * kk.x + kk.y;
    float2 ab = float2(-1.04, 1.04) * a004 + kk.zw;
    float3 mirror = Env(r, s.rough) * (f0 * ab.x + ab.y * saturate(s.spec)) * _EnvPower.rgb;
    color += mirror * _LightEnv * lerp(.3, 1, soft) * s.occlusion;
    color += s.color * (1 - s.metal * .7) * _Bounce.rgb * s.occlusion * (.75 + .25 * n.y);
    return color + s.glow;
}
#endif
