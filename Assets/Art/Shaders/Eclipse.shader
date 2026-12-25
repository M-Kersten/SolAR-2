// A moon in front of the sun, on a sheet that faces the player. All sizes are in radiuses of the moon.
Shader "SolAR/Eclipse"
{
    Properties
    {
        [NoScaleOffset] _Moon("The side of the moon that we see", 2D) = "grey" {}
        _Width("Half the width of the sheet", Float) = 10
        [HDR] _SunColor("Sun", Color) = (2.6, 2.35, 2, 1)
        _RimColor("Light around the moon", Color) = (1, .72, .36, 1)
        _Rim("How strong", Range(0, 1)) = .30
        [HideInInspector] _Sun("Sun (place, radius, how much is visible)", Vector) = (-.3, -.17, .172, 0)
    }

    SubShader
    {
        // After the sky, which it covers, and before the see-through edges of the clouds, which can cover it
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Moon);
            SAMPLER(sampler_Moon);
            float _Width;
            half3 _SunColor;
            half3 _RimColor;
            half _Rim;
            float4 _Sun;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = (input.uv * 2 - 1) * _Width;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float away = length(input.place);
                float pixel = max(fwidth(input.place.x), fwidth(input.place.y)) * .75;
                half moon = 1 - smoothstep(1 - pixel, 1 + pixel, away);
                half3 color = SAMPLE_TEXTURE2D(_Moon, sampler_Moon, input.place * .5 + .5).rgb * moon;

                // Io has a thin shell of gas from its volcanoes. It shines most where the sun is closest behind the edge
                half2 outward = input.place / max(away, .01);
                half side = .55h + .45h * dot(outward, normalize(_Sun.xy));
                half above = max(0, away - 1);
                color += _RimColor * (_Rim * (1 - moon) * (side * exp(-above * 9) + .30h * side * exp(-above * 1.6h)));

                // The sun itself, and its glare. The glare is in your eye, so it also lies over the moon
                float fromSun = length(input.place - _Sun.xy);
                half sun = (1 - smoothstep(_Sun.z - pixel, _Sun.z + pixel, fromSun)) * (1 - moon);
                half end = saturate(1 - away / _Width);
                half glare = 1.1h * exp(-fromSun * 3.4) + .30h * exp(-fromSun * .75) + .10h * exp(-fromSun * .28);
                color += _SunColor * (sun + sqrt(_Sun.w) * glare * end);
                return half4(color, moon);
            }
            ENDHLSL
        }
    }
}
