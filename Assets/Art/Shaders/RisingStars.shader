// The real stars above a place where the player lets the time run. Each of them is a small square on a ball around the player, and the ball turns. They
// are as far away as the sky, and the mountains in the painting hide them. There is no air on Mercury, so they don't twinkle.
Shader "SolAR/Rising Stars"
{
    Properties
    {
        _Brightness("Brightness", Range(0, 8)) = 2.4
        _Cool("Blue Star", Color) = (.72, .84, 1, 1)
        _Warm("Orange Star", Color) = (1, .80, .58, 1)
        _Earth("The Earth", Color) = (.40, .62, 1, 1)
        [NoScaleOffset] _Morning("Where there is sky (R = 1)", 2D) = "white" {}
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Sunrise.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Cool;
                half4 _Warm;
                half4 _Earth;
                half _Brightness;
            CBUFFER_END

            /// How far the place is turned to face the player, in radians. Set by PaintedPlaceView
            float _PaintingTurn;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 square : TEXCOORD0;
                /// How bright it is, and how warm its color is: 0 is blue, 1 is orange. Less than 0 is the Earth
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

            /// 1 where the painting has sky in this direction
            half SkyAt(float3 direction)
            {
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float2 flat = float2(direction.x * turnCosine - direction.z * turnSine, direction.x * turnSine + direction.z * turnCosine);
                float2 place = float2(atan2(flat.x, flat.y) * INV_TWO_PI + .5, asin(clamp(direction.y, -1, 1)) * INV_PI + .5);
                return step(.98h, half(SAMPLE_TEXTURE2D_LOD(_Morning, sampler_Morning, place, 0).r));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 direction = normalize(TransformObjectToWorldDir(input.positionOS.xyz));
                output.positionCS = TransformWorldToHClip(GetCameraPositionWS() + direction * 50);
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                output.square = input.square * 2 - 1;
                output.color = (input.light.y < 0 ? _Earth.rgb : lerp(_Cool.rgb, _Warm.rgb, saturate(input.light.y))) * (input.light.x * _Brightness * _RisingSunLook.z * SkyAt(direction));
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
