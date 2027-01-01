// The model sun: darker and redder at its edge, with bubbles of hot gas that come and go, spots, and bright fields around them
Shader "SolAR/Sun Ball"
{
    Properties
    {
        [NoScaleOffset] _SurfaceMap("Bubbles (R) Other Bubbles (G) Spots And Bright Fields (B)", 2D) = "grey" {}
        [NoScaleOffset] _NoiseMap("Soft Noise (RG)", 2D) = "grey" {}
        _Middle("Middle", Color) = (1, .90, .50, 1)
        _Edge("Edge", Color) = (1, .44, .07, 1)
        _Deep("Between The Bubbles", Color) = (.99, .82, .55, 1)
        _Spin("Turns, In Degrees Per Second", Float) = 1.2
        _Boil("How Often New Bubbles Come, Per Second", Float) = .11
        [HideInInspector] _Shown("How Bright", Range(0, 3)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Middle;
                half4 _Edge;
                half4 _Deep;
                float _Spin;
                float _Boil;
                half _Shown;
            CBUFFER_END

            TEXTURE2D(_SurfaceMap); SAMPLER(sampler_SurfaceMap);
            TEXTURE2D(_NoiseMap);   SAMPLER(sampler_NoiseMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.positionOS.xyz);
                output.uv = float2(input.uv.x - frac(_Time.y * _Spin / 360), input.uv.y);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half towards = saturate(dot(normalize(input.normalWS), GetWorldSpaceNormalizeViewDir(input.positionWS)));

                // Slow streams push the bubbles around. At the poles the picture of them would be a star
                half2 stream = SAMPLE_TEXTURE2D(_NoiseMap, sampler_NoiseMap, input.uv * float2(6, 3) + frac(_Time.y * float2(.004, .007))).rg;
                stream = lerp(.5h, stream, saturate(min(input.uv.y, 1 - input.uv.y) * 4 - .15h));
                half3 map = SAMPLE_TEXTURE2D(_SurfaceMap, sampler_SurfaceMap, input.uv + (stream - .5h) * .006h).rgb;
                // In each place one picture of bubbles turns into the other and back, and every place has its own moment
                half turn = .5h + .5h * sin(TWO_PI * (_Time.y * _Boil + stream.x * 1.6h + stream.y));
                half bubbles = lerp(map.r, map.g, smoothstep(.15h, .85h, turn));
                half dark = saturate(1 - map.b * 2);
                half bright = saturate(map.b * 2 - 1);

                half3 color = lerp(_Edge.rgb, _Middle.rgb, pow(max(towards, .001h), .7h));
                // Hot and less hot regions, a hand wide. Without them the bubbles look like the skin of an animal
                half hot = smoothstep(.25h, .75h, stream.y * .6h + stream.x * .4h);
                color *= lerp(half3(1, .80h, .58h), 1, hot);
                color = lerp(color * _Deep.rgb, color, saturate(.12h + bubbles * 1.3h));
                color += half3(.34h, .27h, .13h) * (bubbles * bubbles * towards * (.35h + .65h * hot));
                // The bright fields only show close to the edge, just as on the real sun
                color += _Middle.rgb * (bright * (1.05h - towards) * .55h);
                color *= lerp(1, half3(.34h, .13h, .03h), dark);
                // When the planets are born it is so bright for a moment, that it is white
                color = lerp(color * min(_Shown, 1), half3(1, .96h, .86h), saturate((_Shown - 1) * .8h));
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
