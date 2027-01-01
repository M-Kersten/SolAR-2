// Stars in a painted evening sky, and whatever moves between them. Each of them is a small square on a ball around the
// player. They are endlessly far away: they don't come closer when the player walks, and hills and houses are in front.
Shader "SolAR/Stars"
{
    Properties
    {
        [NoScaleOffset] _OpenSky("Where The Painting Has Open Sky (white)", 2D) = "white" {}
        _Brightness("Brightness", Range(0, 3)) = 1
        _Glow("Pointed At", Range(0, 1)) = 0
        _Twinkle("Twinkling (only stars do that)", Range(0, 1)) = .35
        _Out("How Many Have Come Out (the brightest first)", Range(0, 1)) = 1
        _Cool("Blue Star", Color) = (.72, .84, 1, 1)
        _Warm("Orange Star", Color) = (1, .80, .58, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_OpenSky);
            SAMPLER(sampler_OpenSky);
            /// How far the painting is turned to the right, in radians. Set by PaintedPlaceView
            float _PaintingTurn;

            CBUFFER_START(UnityPerMaterial)
                half4 _Cool;
                half4 _Warm;
                half _Brightness;
                half _Twinkle;
                half _Glow;
                half _Out;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 square : TEXCOORD0;
                /// Half the brightness, how warm the color is, and when it comes out: 0 is first, 1 is last
                float3 light : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half2 square : TEXCOORD0;
                half3 color : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            half OpenSkyAt(float3 direction)
            {
                float turn, along;
                sincos(_PaintingTurn, turn, along);
                float2 ahead = float2(direction.x * along - direction.z * turn, direction.x * turn + direction.z * along);
                float2 place = float2(atan2(ahead.x, ahead.y) * INV_TWO_PI, asin(clamp(direction.y, -1, 1)) * INV_PI) + .5;
                return SAMPLE_TEXTURE2D_LOD(_OpenSky, sampler_OpenSky, place, 0).r;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 direction = normalize(mul((float3x3)UNITY_MATRIX_M, input.positionOS.xyz));
                output.positionCS = TransformWorldToHClip(GetCameraPositionWS() + direction * 50);
                // As far away as the sky
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                output.square = input.square * 2 - 1;

                // The four corners of a star have the same light, so this is the same for all of them
                float star = input.light.x * 971 + input.light.y * 613;
                half twinkle = 1 + _Twinkle * sin(_Time.y * (5 + 4 * frac(star)) + star * 6.28) * (1 - saturate(direction.y));
                half isOut = smoothstep(0, .22, _Out * 1.22 - input.light.z);
                output.color = lerp(_Cool.rgb, _Warm.rgb, input.light.y) * (input.light.x * 2 * _Brightness * (1 + 2.5 * _Glow) * twinkle * isOut * OpenSkyAt(direction));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half away = saturate(length(input.square));
                half light = exp(-away * away * 11) + .12h * (1 - away) * (1 - away);
                return half4(input.color * light, 0);
            }
            ENDHLSL
        }
    }
}
