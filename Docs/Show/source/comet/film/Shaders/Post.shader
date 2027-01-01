// Adding up the pictures, the glow around bright things, and from light to colours on a screen
Shader "Film/Post"
{
    SubShader
    {
        ZWrite Off ZTest Always Cull Off
        CGINCLUDE
        #pragma target 4.5
        #include "UnityCG.cginc"
        sampler2D _MainTex, _Bloom; float4 _Texel; float _Weight, _Exposure;
        struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
        v2f Vertex(uint id : SV_VertexID) { v2f o; float2 q = float2(id == 1 ? 3 : -1, id == 2 ? 3 : -1); o.pos = float4(q, 0, 1); o.uv = float2(q.x * .5 + .5, .5 - q.y * .5); return o; }
        float3 T(float2 uv) { return tex2Dlod(_MainTex, float4(uv, 0, 0)).rgb; }
        ENDCG
        Pass { Blend One One
            CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment F
            float4 F(v2f i) : SV_Target { float3 c = T(i.uv); c = max(c, 0); return float4(min(c, 30) * _Weight, _Weight); }
            ENDCG }
        Pass { CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment F
            float3 Tame(float3 c) { if (_Texel.z < .5) return c; float l = max(max(c.r, c.g), c.b); return c * (smoothstep(.75, 2.2, l) + .025) * min(1, 9 / max(l, 1e-3)); }
            float4 F(v2f i) : SV_Target
            {
                float2 t = _Texel.xy; float3 c = Tame(T(i.uv)) * .25;
                c += (Tame(T(i.uv + t * float2(1, 1))) + Tame(T(i.uv + t * float2(-1, 1))) + Tame(T(i.uv + t * float2(1, -1))) + Tame(T(i.uv + t * float2(-1, -1)))) * .125;
                c += (Tame(T(i.uv + t * float2(2, 0))) + Tame(T(i.uv - t * float2(2, 0))) + Tame(T(i.uv + t * float2(0, 2))) + Tame(T(i.uv - t * float2(0, 2)))) * .0625;
                return float4(c, 1);
            }
            ENDCG }
        Pass { Blend One One
            CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment F
            float4 F(v2f i) : SV_Target
            {
                float2 t = _Texel.xy; float3 c = T(i.uv) * 4;
                c += (T(i.uv + float2(t.x, 0)) + T(i.uv - float2(t.x, 0)) + T(i.uv + float2(0, t.y)) + T(i.uv - float2(0, t.y))) * 2;
                c += T(i.uv + t) + T(i.uv - t) + T(i.uv + float2(t.x, -t.y)) + T(i.uv + float2(-t.x, t.y));
                return float4(c / 16 * .85, 1);
            }
            ENDCG }
        Pass { CGPROGRAM
            #pragma vertex Vertex
            #pragma fragment F
            float Hash(float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
            // Keeps clear colours clear, also when they are bright
            float3 Neutral(float3 c)
            {
                float start = .76, x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o;
                float peak = max(c.r, max(c.g, c.b)); if (peak < start) return c;
                float d = 1 - start, np = 1 - d * d / (peak + d - start); c *= np / peak;
                float g = 1 - 1 / (.15 * (peak - np) + 1); return lerp(c, np, g);
            }
            float4 F(v2f i) : SV_Target
            {
                float3 c = T(i.uv) + tex2Dlod(_Bloom, float4(i.uv, 0, 0)).rgb * .055;
                c *= _Exposure * _Texel.w;
                float2 q = i.uv - .5; c *= 1 - dot(q, q) * .42;
                c = Neutral(c);
                c = LinearToGammaSpace(saturate(c));
                c = lerp(c, c * c * (3 - 2 * c), .16);
                float l = dot(c, float3(.3, .59, .11)); c = saturate(l + (c - l) * 1.06);
                float g = Hash(i.uv / _Texel.xy + frac(_Texel.z * .618) * 911) - .5;
                return float4(c + g * .010, 1);
            }
            ENDCG }
    }
}
