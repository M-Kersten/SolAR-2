// Cold water in a mug, on Mars. The air is so thin that it boils and freezes at the same time. It lies on a flat round
// sheet; the bubbles are drawn on it.
Shader "SolAR/Mug Water"
{
    Properties
    {
        [MainColor] _Color("Water", Color) = (.275, .468, .509, 1)
        _IceColor("Ice", Color) = (.855, .905, .905, 1)
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Boiling("Boiling", Range(0, 1)) = 0
        _Ice("Ice", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Gale.hlsl"
            #include "PropLighting.hlsl"

            // Across the mug
            #define CELLS 7
            #define ROUNDS 2.1

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _IceColor;
                half _Boiling;
                half _Ice;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.fromMiddle = input.uv * 2 - 1;
                return output;
            }

            /// The slope of the bubbles at a place, and in Z how much of a bubble there is. Every cell has one, that grows and pops
            float3 Bubbles(float2 place, float seed)
            {
                float2 cell = floor(place);
                float chance = PropHash(cell + seed);
                float age = _Time.y * ROUNDS * (.6 + .8 * chance) + chance * 9;
                float2 shift = float2(PropHash(cell + floor(age) * 3.1 + seed), PropHash(cell.yx + floor(age) * 5.7 + seed)) - .5;
                float radius = (.18 + .30 * chance) * sin(frac(age) * PI) * _Boiling;
                float2 from = (frac(place) - .5 - shift * .45) / max(radius, 1e-3);
                float size = dot(from, from);
                return size < 1 ? float3(from, 1) : 0;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float fromMiddle = length(input.fromMiddle);
                clip(1 - fromMiddle);

                float2 place = input.fromMiddle * CELLS * .5;
                float3 bubble = Bubbles(place, 1.7);
                float3 other = Bubbles(place * 1.6 + 5.3, 4.9);
                bubble = bubble.z > 0 ? bubble : other;
                half noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.fromMiddle * .13 + _Time.y * .02 * (1 - _Ice)).r;
                half frost = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.fromMiddle * .31).g;

                float2 slope = bubble.xy * .9 + (noise - .5) * (.25 + .5 * _Boiling) * (1 - _Ice) + (frost - .5) * .5 * _Ice;
                float3 normal = normalize(float3(slope.x, 1, slope.y));
                float3 view = GetWorldSpaceNormalizeViewDir(input.positionWS);
                Light sun = GetMainLight();
                float3 halfway = normalize(sun.direction + view);

                // In the shadow of the edge of the mug
                half edge = smoothstep(1, .72, fromMiddle) * .5h + .5h;
                half3 color = lerp(_Color.rgb * (.75h + .5h * noise), _IceColor.rgb * (.72h + .4h * frost), _Ice);
                color = lerp(color, color + .16h, bubble.z * (1 - _Ice));
                half facing = saturate(dot(normal, sun.direction)) * .5h + .55h;
                half shine = pow(saturate(dot(normal, halfway)), lerp(90, 14, _Ice)) * lerp(1.4h, .25h, _Ice);
                half rim = pow(1 - saturate(dot(normal, view)), 4) * .5h;
                return half4(color * edge * facing * lerp(1, sun.color, .5h) + (shine + rim * (1 - _Ice)) * sun.color, 1);
            }
            ENDHLSL
        }
    }
}
