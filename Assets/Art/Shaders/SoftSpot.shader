// A round spot that fades to nothing at its edge, on a quad: a glow around a lamp, or the shadow under something that
// stands on the real floor. Alpha is how much of what is behind it goes away, also of the camera picture of the headset.
Shader "SolAR/Soft Spot"
{
    Properties
    {
        [MainColor] _Color("Light", Color) = (1, .7, .35, 1)
        _Shade("Shadow", Range(0, 1)) = 0
        _Strength("Strength", Range(0, 1)) = 1
        _Square("Square, for the shadow of a box", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Shade;
                half _Strength;
                half _Square;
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
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromMiddle = input.uv * 2 - 1;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 away = input.fromMiddle * input.fromMiddle;
                half spot = saturate(1 - dot(lerp(away, away * away, _Square), 1));
                spot *= spot * _Strength;
                return half4(_Color.rgb, _Shade) * spot;
            }
            ENDHLSL
        }
    }
}
