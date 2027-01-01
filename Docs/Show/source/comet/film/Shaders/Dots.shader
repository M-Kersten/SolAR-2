// Mist, dust, sparks and tails: soft dots that always face the camera
Shader "Film/Dots"
{
    SubShader
    {
        Pass { ZWrite Off Cull Off Blend One OneMinusSrcAlpha
            CGPROGRAM
            #pragma target 4.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "UnityCG.cginc"
            struct Dot { float3 p; float size; float4 c; float3 v; float turn; };
            StructuredBuffer<Dot> _Dots;
            float3 _Right, _Up; float _Later;
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float4 c : TEXCOORD1; float kind : TEXCOORD2; };
            float Hash(float2 p) { float3 q = frac(float3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
            float Noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y); }
            v2f Vertex(uint id : SV_VertexID)
            {
                static const float2 corner[6] = { float2(-1,-1), float2(1,-1), float2(1,1), float2(-1,-1), float2(1,1), float2(-1,1) };
                Dot d = _Dots[id / 6]; v2f o; float2 q = corner[id % 6];
                if (d.c.a > 1.1 && d.c.a < 1.5) q.x *= .2 + .8 * abs(cos(d.turn * 5));   // confetti turns over and over
                float s, c; sincos(d.turn, s, c);
                float3 p = d.p + d.v * _Later;
                p += (_Right * (q.x * c - q.y * s) + _Up * (q.x * s + q.y * c)) * d.size;
                o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.uv = corner[id % 6]; o.c = d.c; o.kind = d.turn;
                return o;
            }
            float4 Fragment(v2f i) : SV_Target
            {
                float r = length(i.uv); if (r > 1) discard;
                float a;
                if (i.c.a > 1.5)          // a small bright grain
                { a = smoothstep(1, .55, r); return float4(i.c.rgb * a, 0); }
                if (i.c.a > 1.1) { a = smoothstep(1, .9, r); return float4(i.c.rgb * a, a); }
                float n = Noise(i.uv * 1.7 + i.kind * 7.3) * .6 + Noise(i.uv * 4.1 + i.kind * 3.1) * .4;
                a = pow(saturate(1 - r), 1.4) * saturate(n * 1.9 - .25);
                return float4(i.c.rgb, i.c.a) * a;
            }
            ENDCG }
    }
}
