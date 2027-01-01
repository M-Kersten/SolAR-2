// Glass: see-through in the middle, a mirror at the edge
Shader "Film/Glass"
{
    Properties { _Color("Tint", Vector) = (.8,.95,.95,.05) _Glow("Glow", Vector) = (0,0,0,0) _Rough("Roughness", Float) = .04 _Edge("Edge", Float) = 1 _Frost("Frost", Vector) = (0,20,0,0) _MapOn("Picture", Float) = 0 _Map("Picture", 2D) = "white" {} _Lean("Lean", Vector) = (0,0,0,0) _Tube("Tube", Float) = 0 }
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
        Pass { ZWrite Off Blend One OneMinusSrcAlpha
            CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            float4 _Color, _Glow, _Frost; float _Rough, _Edge, _MapOn; sampler2D _Map;
            float4 Fragment(v2f i) : SV_Target
            {
                float3 V = normalize(_Eye.xyz - i.wpos), n = normalize(i.n); if (dot(n, V) < 0) n = -n;
                float nv = saturate(dot(n, V)), f = .04 + .96 * pow(1 - nv, 4.2) * _Edge;
                float3 L = _LightPos.xyz, C = _LightColor.rgb;
                if (_LightPos.w > .5) { float3 to = _LightPos.xyz - i.wpos; float d2 = dot(to, to); L = to / sqrt(d2); C *= smoothstep(_SpotDir.w, lerp(_SpotDir.w, 1, .35), dot(-L, _SpotDir.xyz)) / max(d2, .01); }
                float3 H = normalize(L + V);
                float a2 = .0022, nh = saturate(dot(n, H)), q = nh * nh * (a2 - 1) + 1;
                float3 c = Env(reflect(-V, n), _Rough) * f * _EnvPower.rgb * _LightEnv;
                c += (_LightSpec > 0 ? 1 : 0) * min(a2 / (q * q), 60) * .25 * (.04 + f) * C * step(0, dot(n, L)) * (_LightPos.w > .5 ? 0 : 1);
                float alpha = saturate(_Color.a + f * .55);
                float3 lit = C * saturate(dot(n, L) * .5 + .5) * .5 + _Bounce.rgb;
                c += _Color.rgb * _Color.a * lit + _Glow.rgb * _Glow.a;
                if (_Frost.x > 0)
                {
                    float on = smoothstep(1 - _Frost.x, 1.3 - _Frost.x, Fbm(i.opos * _Frost.y) + .2);
                    c = lerp(c, float3(.82, .92, 1) * lit * 1.3, on * .8); alpha = lerp(alpha, .85, on);
                }
                if (_MapOn > .5) { float4 m = tex2D(_Map, i.uv); c = lerp(c, m.rgb * lit, m.a); alpha = lerp(alpha, 1, m.a); }
                return float4(c, alpha);
            }
            ENDCG }
    }
}
