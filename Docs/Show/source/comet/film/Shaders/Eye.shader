// An eyeball that looks along its own z
Shader "Film/Eye"
{
    Properties { _Iris("Iris", Vector) = (.25,.45,.2,.42) _Pupil("Pupil", Float) = .20 _White("White", Vector) = (.93,.91,.87,1) _Lean("Lean", Vector) = (0,0,0,0) _Tube("Tube", Float) = 0 }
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
            float4 _Iris, _White; float _Pupil;
            float4 Fragment(v2f i) : SV_Target
            {
                Surf s;
                float3 d = normalize(i.opos) * float3(1, 1, -1);
                float r = d.z > 0 ? length(d.xy) : 2, a = atan2(d.y, d.x), soft = max(fwidth(length(d.xy)), .004);
                float3 color = _White.rgb;
                float iris = smoothstep(_Iris.w + soft, _Iris.w - soft, r);
                float fibre = Noise(float3(cos(a) * 9, sin(a) * 9, r * 5)) * .5 + .6;
                float3 ic = _Iris.rgb * fibre * lerp(1.7, .65, smoothstep(_Pupil, _Iris.w, r));
                ic *= 1 - .75 * smoothstep(_Iris.w - .09, _Iris.w, r);
                color = lerp(color * (1 - .18 * smoothstep(_Iris.w + .12, _Iris.w, r)), ic, iris);
                color = lerp(color, .012, smoothstep(_Pupil + soft, _Pupil - soft, r));
                s.ng = normalize(i.n); s.n = s.ng; s.color = color; s.rough = .10; s.metal = 0; s.sheen = 0; s.skin = .12 * (1 - iris); s.spec = 1; s.occlusion = 1;
                // Always a small star of light in the eye, up and to the left of the camera
                float3 V = normalize(_Eye.xyz - i.wpos), R = reflect(-V, s.ng), side = normalize(cross(float3(0, 1, 0), V));
                float3 lamp = normalize(V * .72 + float3(0, .52, 0) - side * .42);
                s.glow = smoothstep(.970, .982, dot(R, lamp)) * .95;
                return float4(Shade(s, i.wpos), 1);
            }
            ENDCG }
    }
}
