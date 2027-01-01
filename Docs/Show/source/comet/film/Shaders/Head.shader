// A human head: skin with a blush, and a mouth that is drawn on it and moves with the words
Shader "Film/Head"
{
    Properties
    {
        _Color("Skin", Vector) = (.6,.4,.3,1)
        _Blush("Blush", Vector) = (.8,.3,.2,.3)
        _Lips("Lips", Vector) = (.6,.05,.08,1)
        _Mouth("Width, open, round, smile", Vector) = (.05,.01,0,.2)
        _Place("Middle x, y, tilt, teeth", Vector) = (0,0,0,1)
        _Tongue("Tongue x, y, size, out", Vector) = (0,0,1,0)
        _Shadow("Eye shadow", Vector) = (.4,.2,.5,.6)
        _EyeL("Eye", Vector) = (.05,.1,.05,0)
        _Cheeks("Blush places", Vector) = (.1,0,.05,0)
        _Rough("Roughness", Float) = .5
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
            float4 _Color, _Blush, _Lips, _Mouth, _Place, _Tongue, _Shadow, _EyeL, _Cheeks;
            float _Rough;

            // The edge of the open mouth: a flat ellipse of which the corners go up in a smile. Below zero is inside
            float MouthEdge(float2 p, float grow)
            {
                float w = _Mouth.x + grow, h = _Mouth.y * .5 + grow * .92;
                float x = p.x / w;
                float curve = _Mouth.w * _Mouth.x * (x * x - .35);
                // More open below than above: the lower jaw moves
                float2 q = float2(p.x, p.y - curve);
                float hh = max(q.y > 0 ? h * .72 : h * 1.28, 5e-4);
                float power = lerp(2.0, 2.35, saturate(_Mouth.y * 14)) ;
                float r = pow(pow(abs(q.x) / w, lerp(2.6, power, saturate(_Mouth.z))) + pow(abs(q.y) / max(hh, 1e-4), 2.0), .5);
                return (r - 1) * min(w, hh);
            }

            float4 Fragment(v2f i) : SV_Target
            {
                Surf s;
                s.ng = normalize(i.n); s.n = s.ng;
                float3 p = i.opos;
                float front = saturate(-i.on.z * 4 - .2);
                float3 color = _Color.rgb;
                float cheek = exp(-pow(length(float2(abs(p.x) - _Cheeks.x, p.y - _Cheeks.y)) / _Cheeks.z, 2)) * front;
                color = lerp(color, _Blush.rgb, cheek * _Blush.a);
                float lid = exp(-pow(length(float2(abs(p.x) - _EyeL.x, (p.y - _EyeL.y) * 1.15)) / _EyeL.z, 6)) * front;
                color = lerp(color, _Shadow.rgb, lid * _Shadow.a);
                s.rough = _Rough; s.metal = 0; s.sheen = .05; s.skin = .8; s.spec = .9; s.occlusion = 1; s.glow = 0;

                float2 q = p.xy - _Place.xy; float sn, cs; sincos(_Place.z, sn, cs); q = float2(q.x * cs + q.y * sn, q.y * cs - q.x * sn);
                if (i.on.z < -.15 && abs(q.x) < .12 && abs(q.y) < .1)
                {
                    float e = 6e-4, soft = 7e-4;
                    // The upper lip has a dip in the middle
                    float bow = .0022 * exp(-q.x * q.x / 5e-5);
                    float thick = .0074 * lerp(1, .72, saturate(_Mouth.y * 12));
                    float lipIn = MouthEdge(q, 0), lipOut = MouthEdge(q + float2(0, q.y > 0 ? bow : 0), thick);
                    float isLip = smoothstep(soft, -soft, lipOut);
                    float hole = smoothstep(soft, -soft, lipIn) * smoothstep(.0008, .0035, _Mouth.y);
                    if (isLip > 0)
                    {
                        // Round lips: high in the middle between their two edges
                        float mid = saturate((lipIn) / thick);
                        float2 g = float2(MouthEdge(q + float2(e, 0), 0) - lipIn, MouthEdge(q + float2(0, e), 0) - lipIn) / e;
                        float slope = (mid - .5) * 1.7;
                        float3 wx = normalize(mul((float3x3)unity_ObjectToWorld, float3(1, 0, 0))), wy = normalize(mul((float3x3)unity_ObjectToWorld, float3(0, 1, 0)));
                        s.n = normalize(lerp(s.n, normalize(s.n + (wx * g.x + wy * g.y) * slope), isLip));
                        color = lerp(color, _Lips.rgb * lerp(.72, 1.05, saturate(mid * 3)), isLip);
                        s.rough = lerp(s.rough, .30, isLip); s.skin = lerp(s.skin, .35, isLip);
                    }
                    if (hole > 0)
                    {
                        float3 inside = lerp(float3(.075, .012, .018), float3(.22, .03, .035), saturate(-q.y / max(_Mouth.y, .004) + .2));
                        float curve = _Mouth.w * _Mouth.x * (pow(q.x / _Mouth.x, 2) - .35);
                        // Teeth hang from above and don't move with the jaw
                        float teeth = smoothstep(soft, -soft, -(q.y - curve - _Mouth.y * .36 + min(_Mouth.y * .34, .0085))) * _Place.w * smoothstep(.004, .010, _Mouth.y);
                        float2 tq = (q - float2(_Tongue.x, _Tongue.y - _Mouth.y * .52)) / float2(_Mouth.x * .62, max(_Mouth.y * .42, .003)) / _Tongue.z;
                        float tongue = smoothstep(1.05, .92, length(tq));
                        inside = lerp(inside, float3(.62, .16, .17), tongue);
                        inside = lerp(inside, float3(.93, .90, .84), teeth);
                        color = lerp(color, inside, hole);
                        s.spec = lerp(s.spec, .35, hole); s.skin = lerp(s.skin, .2, hole);
                        // It is dark further in
                        color *= lerp(1, lerp(.55, 1, saturate(-lipIn / .006)), hole * .6);
                    }
                    // A soft shade below the lower lip
                    color *= 1 - .20 * (1 - isLip) * exp(-pow((q.y + _Mouth.y * .64 + .0125) / .0055, 2)) * exp(-pow(q.x / (_Mouth.x * .75), 2));
                }
                s.color = color;
                return float4(Shade(s, i.wpos), 1);
            }
            ENDCG }
    }
}
