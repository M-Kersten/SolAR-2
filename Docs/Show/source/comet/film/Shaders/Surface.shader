// Everything that isn't a face: a colour, a second colour in a pattern, and a relief, all worked out on the spot
Shader "Film/Surface"
{
    Properties
    {
        _Color("Color", Vector) = (1,1,1,1)
        _Color2("Second color", Vector) = (1,1,1,1)
        _Rough("Roughness", Float) = .5
        _Metal("Metal", Float) = 0
        _Sheen("Sheen", Float) = 0
        _Skin("Skin", Float) = 0
        _Spec("Shine", Float) = 1
        _Glow("Glow", Vector) = (0,0,0,0)
        _Kind("Pattern", Float) = 0
        _Scale("Scale of the pattern", Vector) = (1,1,1,1)
        _Bump("Relief", Float) = 0
        _MapOn("Picture", Float) = 0
        _MapGlow("Picture gives light", Float) = 0
        _Map("Picture", 2D) = "white" {}
        _MapST("Picture place", Vector) = (1,1,0,0)
        _Frost("Frost", Vector) = (0,0,0,0)
        _Tube("Tube", Float) = 0
        _P0("P0", Vector) = (0,0,0,1)
        _P1("P1", Vector) = (0,0,1,0)
        _P2("P2", Vector) = (0,0,2,0)
        _P3("P3", Vector) = (0,0,3,0)
        _Lean("Lean", Vector) = (0,0,0,0)
        _Extra("Extra", Vector) = (0,0,0,0)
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
            float4 _Color, _Color2, _Glow, _Scale, _MapST, _Frost, _Extra;
            float _Rough, _Metal, _Sheen, _Skin, _Spec, _Kind, _Bump, _MapOn, _MapGlow;
            sampler2D _Map, _Inset;

            // height (relief) and a mix between the two colours
            float2 Pattern(float3 p)
            {
                p *= _Scale.xyz;
                int k = (int)(_Kind + .5);
                if (k == 1) // wood, the grain along x
                {
                    float bend = Noise(p * float3(.7, 2, 2)) * 1.6;
                    float ring = abs(frac(Noise(p * float3(.35, 3.2, 3.2) + bend) * 5) - .5) * 2;
                    float fine = Noise(p * float3(3, 60, 60));
                    return float2(fine * .5 - ring * .3, saturate(ring * .55 + fine * .45));
                }
                if (k == 2) // wool
                {
                    float2 c = Cells(p * 1.0 + Noise(p * .3) * 1.5);
                    float f = Noise(p * 3.1);
                    return float2((c.y - c.x) * 1.2 + f * .5, saturate(c.x * .9 + f * .35 - .25));
                }
                if (k == 3) // plaster
                {
                    float f = Fbm(p); return float2(f, f);
                }
                if (k == 4) // dirty ice
                {
                    float f = Fbm(p) + Fbm(p * 5.1) * .3; float2 c = Cells(p * 2.3 + f);
                    float ice = smoothstep(.60, .74, Fbm(p * 1.7 + 11) + c.x * .14);
                    return float2(f * 1.2 + (c.y - c.x) * .25 - ice * .10, ice);
                }
                if (k == 5) // leather
                {
                    float2 c = Cells(p); return float2(smoothstep(0, .22, c.y - c.x) * .6 + Noise(p * .23) * .4, Noise(p * .12));
                }
                if (k == 6) // knitted
                {
                    float2 q = p.xy; float row = q.y; q.x += (abs(frac(row) - .5)) * .8; 
                    float s = abs(sin(q.x * 3.14159)); return float2(s * (1 - pow(abs(frac(row) * 2 - 1), 4)), 1 - s * .8);
                }
                if (k == 7) // powder
                {
                    float f = Noise(p) * .6 + Noise(p * 3.7) * .3; return float2(f, f);
                }
                if (k == 8) // dots
                {
                    float2 q = p.xy; q.x += floor(q.y) * .5; float2 f = frac(q) - .5; return float2(0, 1 - smoothstep(.20, .23, length(f)));
                }
                if (k == 9) // stripes along y
                {
                    return float2(0, smoothstep(.48, .52, frac(p.x)));
                }
                if (k == 10) // boards of a floor, along x
                {
                    float row = floor(p.z); float x = p.x + Hash(float3(row, 3, 7)) * 9; float board = floor(x / 6);
                    float tint = Hash(float3(row, board, 2));
                    float gap = min(min(frac(p.z), 1 - frac(p.z)), min(frac(x / 6), 1 - frac(x / 6)) * 6);
                    float3 q = float3(x + tint * 50, p.y, p.z * .5 + tint * 9);
                    float ring = abs(frac(Noise(q * float3(.22, 1.4, 1.9) + Noise(q * .5)) * 4) - .5) * 2;
                    float fine = Noise(q * float3(1.4, 30, 34));
                    return float2(smoothstep(0, .045, gap) * 1.2 + fine * .10, saturate(ring * .30 + fine * .25 + tint * .55 + (1 - smoothstep(.0, .03, gap)) * .9));
                }
                if (k == 11) // clouds and land of a small world
                {
                    float f = Fbm(p * float3(1, 1.6, 1) + Fbm(p * 1.7) * 1.4); return float2(f * .5, smoothstep(_Scale.w - .06, _Scale.w + .06, f));
                }
                if (k == 12) // bands of a gas planet
                {
                    float w = Noise(p * 3) * .35 + Noise(p * 8) * .12; float b = sin((p.y + w * .35) * 9) * .5 + .5; return float2(0, smoothstep(.2, .8, b + Noise(p * float3(1, 22, 1)) * .35 - .17));
                }
                return 0;
            }

            float4 Fragment(v2f i) : SV_Target
            {
                Surf s;
                s.ng = normalize(i.n); s.n = s.ng;
                float3 V = normalize(_Eye.xyz - i.wpos);
                float2 pat = 0;
                float3 color = _Color.rgb * i.ex.rgb;
                float rough = _Rough;
                [branch] if (_Kind > .5)
                {
                    pat = Pattern(i.opos);
                    color = lerp(color, _Color2.rgb * i.ex.rgb, pat.y * _Color2.a);
                    [branch] if (_Bump > 0)
                    {
                        // The relief, from three points close by on the surface
                        float3 t = normalize(cross(i.on, abs(i.on.y) < .9 ? float3(0, 1, 0) : float3(1, 0, 0))), b = cross(i.on, t);
                        float e = .12 / max(max(_Scale.x, _Scale.y), _Scale.z);
                        if (_Kind == 1 || _Kind == 10) e *= .3;
                        float hx = Pattern(i.opos + t * e).x - pat.x, hy = Pattern(i.opos + b * e).x - pat.x;
                        float3 wt = normalize(mul((float3x3)unity_ObjectToWorld, t)), wb = normalize(mul((float3x3)unity_ObjectToWorld, b));
                        if (_Tube > .5) { wt = normalize(cross(s.ng, float3(0, 1, .1))); wb = cross(s.ng, wt); }
                        s.n = normalize(s.ng - (wt * hx + wb * hy) * _Bump);
                    }
                }
                float3 glow = _Glow.rgb * _Glow.a * i.ex.a;
                [branch] if (_MapOn > .5)
                {
                    float4 m = tex2Dbias(_Map, float4(i.uv * _MapST.xy + _MapST.zw, 0, -.7));
                    color = lerp(color, m.rgb, m.a);
                    glow += m.rgb * m.a * _MapGlow;
                }
                if (_MapOn < -.5)   // a television: what the other camera sees
                {
                    float2 uv = i.uv; 
                    float3 m = tex2Dlod(_Inset, float4(uv, 0, 0)).rgb;
                    float line1 = .86 + .14 * sin(uv.y * 240 * 6.2832);
                    float snow = Hash(float3(floor(uv * float2(260, 195)), floor(_Now * 25)));
                    float roll = smoothstep(.0, .12, frac(uv.y * .7 + _Now * .13)) * smoothstep(.3, .12, frac(uv.y * .7 + _Now * .13));
                    m = lerp(m * line1 * (1 + roll * .12), snow * float3(.75, .85, .9), saturate(_Extra.x));
                    float2 q = uv * 2 - 1; m *= 1 - .35 * dot(q * q, q * q);
                    color = .02; glow = m * _Extra.y;
                }
                [branch] if (_Frost.x > 0)
                {
                    float f = Fbm(i.opos * _Frost.y) + s.ng.y * .16; float on = smoothstep(1 - _Frost.x * 1.1, 1.25 - _Frost.x * 1.1, f + .22);
                    float3 sp = Hash3(floor(i.opos * _Frost.y * 26));
                    color = lerp(color, float3(.80, .90, .97), on * .88);
                    rough = lerp(rough, .55, on);
                    s.n = normalize(s.n + (sp - .5) * on * .45);
                    glow += on * step(.985, sp.x) * pow(saturate(dot(s.n, V)), 3) * 1.1;
                }
                s.color = color; s.rough = saturate(rough + (pat.y - .5) * _Color2.a * .08); s.metal = _Metal; s.sheen = _Sheen; s.skin = _Skin; s.spec = _Spec; s.occlusion = 1; s.glow = glow;
                return float4(Shade(s, i.wpos), 1);
            }
            ENDCG }
    }
}
