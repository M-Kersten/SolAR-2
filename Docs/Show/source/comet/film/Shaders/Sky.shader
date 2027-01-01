// What is behind everything: a painted cloth, or the night with stars
Shader "Film/Sky"
{
    SubShader
    {
        Pass { ZWrite Off ZTest Always Cull Off
            CGPROGRAM
            #pragma target 4.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "UnityCG.cginc"
            float3 _Low, _High, _CamX, _CamY, _CamZ; float4 _Jit; float _Stars, _HasBack; sampler2D _Back;
            struct v2f { float4 pos : SV_POSITION; float2 q : TEXCOORD0; };
            v2f Vertex(uint id : SV_VertexID) { v2f o; float2 q = float2(id == 1 ? 3 : -1, id == 2 ? 3 : -1); o.pos = float4(q, 0, 1); o.q = float2(q.x, -q.y); return o; }
            float3 Hash3(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
            float Noise(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float r = 0; for (int k = 0; k < 8; k++) { float3 g = float3(k & 1, (k >> 1) & 1, k >> 2); float3 w = lerp(1 - f, f, g); r += Hash3(i + g).x * w.x * w.y * w.z; } return r; }
            float4 Fragment(v2f i) : SV_Target
            {
                float2 q = i.q + _Jit.xy * 2;
                float3 d = normalize(_CamZ + _CamX * q.x + _CamY * q.y);
                float3 c = lerp(_Low, _High, smoothstep(-.25, .75, d.y));
                if (_Stars > 0)
                {
                    float n = Noise(d * 3.1 + 5) * .6 + Noise(d * 7.7) * .3 + Noise(d * 17) * .1;
                    float band = exp(-pow(dot(d, normalize(float3(.35, .8, -.5))) * 3.1, 2));
                    c += float3(.050, .070, .115) * band * (n * 1.7 - .35) * 1.3 + float3(.022, .010, .034) * smoothstep(.36, .86, Noise(float3(dot(d, float3(.6, .64, .48)), dot(d, float3(-.8, .48, .36)), dot(d, float3(0, -.6, .8))) * 2.1 + 31) * .62 + Noise(d.zxy * 4.7 + 9) * .38);
                    [loop] for (int k = 0; k < 3; k++)
                    {
                        float3 p = d * (90 + k * 85); float3 cell = floor(p), h = Hash3(cell + k * 17), f = frac(p) - .5 - (h - .5) * .7;
                        // Only where the ball passes through this cell
                        float size = .10 + .09 * h.y; float r = length(f - d * dot(f, d));
                        float on = step(1 - _Stars * .0009 * (1 + band * 1.6), h.z);
                        c += lerp(float3(.75, .86, 1), float3(1, .86, .68), h.x) * on * exp(-r * r / (size * size)) * (.35 + 2.6 * pow(h.y, 6)) * (1 - .25 * k);
                    }
                }
                if (_HasBack > .5) { float2 uv = float2(atan2(d.x, d.z) * .15915494 + .5, asin(clamp(d.y, -1, 1)) * .31830989 + .5); c = tex2Dlod(_Back, float4(uv, 0, 0)).rgb; }
                return float4(c, 1);
            }
            ENDCG }
    }
}
