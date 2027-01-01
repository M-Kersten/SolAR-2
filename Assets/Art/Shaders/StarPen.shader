// Points and lines of light in the night sky: the stars of a constellation, the lines between them, and sparks that fly up.
// StarPenView draws them anew in every frame, already in the world and turned to the player.
Shader "SolAR/Star Pen"
{
    Properties
    {
        _Brightness("Brightness", Range(0, 3)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-40" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half _Brightness;
            CBUFFER_END

            /// A star is on the skin of somebody, and half of it would be inside. So to what is in front of it, it is this much closer
            #define CLOSER .8

            struct Attributes
            {
                float4 positionWS : POSITION;
                /// The place on the square, from -1 to 1. Then 0 for a point and 1 for a line, and how far this is along the line in degrees
                float4 shape : TEXCOORD0;
                float3 light : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 shape : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformWorldToHClip(input.positionWS.xyz);
                float4 closer = TransformWorldToHClip(lerp(GetCameraPositionWS(), input.positionWS.xyz, CLOSER));
                output.positionCS.z = closer.z / closer.w * output.positionCS.w;
                output.shape = input.shape;
                output.light = input.light * _Brightness;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half away = saturate(length(input.shape.xy));
                half star = exp(-away * away * 14) + .16h * (1 - away) * (1 - away);
                // As if somebody drew it with chalk: not everywhere as bright
                half chalk = .78h + .22h * sin(input.shape.w * 5.3 + 2 * sin(input.shape.w * 1.7));
                half stripe = exp(-input.shape.x * input.shape.x * 5) * saturate((1 - abs(input.shape.x)) * 4) * chalk;
                return half4(input.light * lerp(star, stripe, input.shape.z), 0);
            }
            ENDHLSL
        }
    }
}
