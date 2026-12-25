// The painted ground right around the player. Real objects throw their shadow on it, as dark as the shadows in the painting.
Shader "SolAR/Painted Ground"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Shade("Light In A Shadow", Color) = (.14, .14, .14, 1)
        [Header(Light that comes and goes)]
        [Toggle(_LIGHTNING)] _HasLightning("Lightning, or lava", Float) = 0
        [NoScaleOffset] _Strikes("Light of four sources (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Things that move over the ground)]
        [Toggle(_BALLS)] _HasBalls("Balls that lie on it", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma shader_feature_local_fragment _LIGHTNING
            #pragma shader_feature_local_fragment _BALLS
            #include "Painting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Shade;
            CBUFFER_END

            /// Two balls on the ground: the middle in xyz, and the radius. Set by SnowmanView
            float4 _FirstBall;
            float4 _SecondBall;

            /// How dark it gets right under a ball. Some light still comes from the ground around it
            #define UNDER_A_BALL .75

            /// The part of the light from all sides that a ball takes away from the ground under it
            half ShadeOf(float4 ball, float3 positionWS)
            {
                float3 toBall = ball.xyz - positionWS;
                float squared = dot(toBall, toBall) + 1e-4;
                return saturate(toBall.y * ball.w * ball.w / (squared * sqrt(squared)));
            }

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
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
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half light = GetMainLight(TransformWorldToShadowCoord(input.positionWS)).shadowAttenuation;
                half3 color = SamplePainting(input.fromPainter) * lerp(_Shade.rgb, 1, light);
                #if defined(_BALLS)
                color *= (1 - UNDER_A_BALL * ShadeOf(_FirstBall, input.positionWS)) * (1 - UNDER_A_BALL * ShadeOf(_SecondBall, input.positionWS));
                #endif
                #if defined(_LIGHTNING)
                color += SampleStrikes(PlaceInPainting(input.fromPainter));
                #endif
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
