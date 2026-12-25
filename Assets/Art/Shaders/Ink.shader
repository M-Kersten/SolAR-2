// Ink on paper: words from the printed sheet, or the picture of a stamp. It lies on a flat square in front of the paper. A
// stamp that rolls prints from left to right.
Shader "SolAR/Ink"
{
    Properties
    {
        [NoScaleOffset][MainTexture] _Print("Print", 2D) = "black" {}
        [Toggle] _InAlpha("The print is in its alpha", Float) = 0
        [MainColor] _Color("Ink", Color) = (.114, .165, .161, 1)
        _WordsOnSheet("Place On The Sheet (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _Size("Size in millimetres (X Y), for the wear", Vector) = (100, 50, 0, 0)
        _Rolled("How far it is printed", Range(0, 1)) = 1
        _Wear("Wear", Range(0, .5)) = .1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            // Alpha stays as it is, because with passthrough it decides how much of the room is visible
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "PropLighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _WordsOnSheet;
                float4 _Size;
                half4 _Color;
                float _Rolled;
                half _InAlpha;
                half _Wear;
            CBUFFER_END

            TEXTURE2D(_Print);
            SAMPLER(sampler_Print);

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
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half4 print = SAMPLE_TEXTURE2D(_Print, sampler_Print, _WordsOnSheet.xy + input.uv * _WordsOnSheet.zw);
                half ink = lerp(print.r, print.a, _InAlpha) * step(input.uv.x, _Rolled);
                clip(ink - .01h);
                return half4(_Color.rgb, ink * PropInk(input.uv * _Size.xy, _Wear));
            }
            ENDHLSL
        }
    }
}
