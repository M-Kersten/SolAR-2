// The lamp behind a machine key: bright in the gap around the key, with a soft glow on the box
Shader "SolAR/Key Lamp"
{
    Properties
    {
        [MainColor] _Color("Color", Color) = (1, .72, .34, 1)
        _Lit("Lit", Range(0, 1)) = 0
        _Opening("Half Opening (X Y Corner) And Glow, In Metres", Vector) = (.10875, .03725, .010, .012)
        [Toggle] _Hollow("Only Around The Key, For One That Sinks Below The Edge", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Opening;
                half4 _Color;
                half _Lit;
                half _Hollow;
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
                float2 place : TEXCOORD0; // in metres from the middle, on a key of its normal size
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                // The lamp itself is never scaled along Z, so what is left there is the scale of the whole box with keys
                output.place = (input.uv - .5) * float2(length(UNITY_MATRIX_M._m00_m10_m20), length(UNITY_MATRIX_M._m01_m11_m21)) / length(UNITY_MATRIX_M._m02_m12_m22);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 corner = abs(input.place) - _Opening.xy + _Opening.z;
                float away = length(max(corner, 0)) + min(max(corner.x, corner.y), 0) - _Opening.z;
                half glow = away < 0 ? .95h * (1 - _Hollow) : .42h * exp(-away / _Opening.w) * saturate(1 - away / .026);
                return half4(_Color.rgb * glow * _Lit, 0);
            }
            ENDHLSL
        }
    }
}
