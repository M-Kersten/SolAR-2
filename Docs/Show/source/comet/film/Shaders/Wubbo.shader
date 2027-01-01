// Wubbo with the pictures he has in the game, and his face of small lights
Shader "Film/Wubbo"
{
    Properties
    {
        _Base("Color", 2D) = "white" {}
        _Mask("Occlusion, smoothness, glow, metal", 2D) = "white" {}
        _Normal("Normal", 2D) = "bump" {}
        _GlowColor("Glow", Vector) = (.35,.85,1,1)
        _LeftEye("Left eye", Vector) = (10.4,0,5.8,7.8)
        _LeftLids("Left lids", Vector) = (20,0,-20,0)
        _RightEye("Right eye", Vector) = (-10.4,0,5.8,7.8)
        _RightLids("Right lids", Vector) = (20,0,-20,0)
        _Look("How bright", Vector) = (1,1,0,0)
        _Lean("Lean", Vector) = (0,0,0,0)
        _Tube("Tube", Float) = 0
    }
    SubShader
    {
        Cull Off
        CGINCLUDE
        #pragma target 4.5
        #include "Film.hlsl"
        ENDCG
        Pass { CGPROGRAM
            #pragma vertex ShadowVertex
            #pragma fragment ShadowFragment
            ENDCG }
        Pass { CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            sampler2D _Base, _Mask, _Normal;
            float4 _GlowColor, _LeftEye, _LeftLids, _RightEye, _RightLids, _Look;

            float2 EyeEdge(float2 p, float4 eye, float4 lids)
            {
                p -= eye.xy;
                float2 q = p / eye.zw; float size = length(q);
                float whole = size * (size - 1) / max(length(q / eye.zw), 1e-3);
                float top = p.y - lids.x - lids.y * p.x, bottom = lids.z + lids.w * (1 - q.x * q.x) - p.y;
                return float2(max(whole, max(top, bottom)), whole);
            }
            float2 Eyes(float2 p) { return min(EyeEdge(p, _LeftEye, _LeftLids), EyeEdge(p, _RightEye, _RightLids)); }

            float3 Face(float2 p, float3 glow)
            {
                float2 size = fwidth(p); float pixel = max(max(size.x, size.y), 1e-4);
                float detail = 1 - smoothstep(.45, .9, pixel);
                float2 middle = floor(p) + .5, corner = abs(p - middle) - .22;
                float edge = length(max(corner, 0)) + min(max(corner.x, corner.y), 0) - .19;
                float light = lerp(.64, saturate(.5 - edge / pixel), detail);
                float2 here = Eyes(p);
                float e = lerp(here.x, Eyes(middle).x, detail);
                float on = saturate(.5 - e / max(pixel, 1)), core = saturate(-e * .16);
                float3 lit = lerp(glow, 1, .08 + core * .30) * on * (light * .85 + .22) * 2.3;
                float3 halo = glow * exp(-max(here.y, 0) * .42 - max(here.x, 0) * .16) * .10;
                return (lit + halo) * _Look.x + float3(.003, .0045, .008) * light;
            }

            float4 Fragment(v2f i) : SV_Target
            {
                Surf s;
                float3 base = tex2Dbias(_Base, float4(i.uv, 0, -.6)).rgb; float4 m = tex2Dbias(_Mask, float4(i.uv, 0, -.6));
                float3 relief = tex2Dbias(_Normal, float4(i.uv, 0, -.6)).rgb * 2 - 1;
                s.ng = normalize(i.n);
                float3 dx = ddx(i.wpos), dy = ddy(i.wpos); float2 ux = ddx(i.uv), uy = ddy(i.uv);
                float3 px = cross(dy, s.ng), py = cross(s.ng, dx);
                float3 t = px * ux.x + py * uy.x, b = px * ux.y + py * uy.y;
                float len = max(dot(t, t), dot(b, b));
                s.n = len > 1e-14 && m.b < .5 ? normalize((t * relief.x + b * relief.y) / sqrt(len) + s.ng * relief.z) : s.ng;
                s.color = base; s.rough = max(1 - m.g, .06); s.metal = m.a; s.sheen = m.g < .14 ? .25 : 0; s.skin = 0; s.spec = 1; s.occlusion = m.r;
                float3 glow = _GlowColor.rgb;
                s.glow = glow * m.b * 1.7 * _Look.y;
                if (i.ex.x > -500) { s.color = float3(.012, .015, .028); s.rough = .10; s.glow = Face(i.ex.xy, glow); s.spec = .75; }
                return float4(Shade(s, i.wpos), 1);
            }
            ENDCG }
    }
}
