// Dust, steam and sparks: soft round spots with the color of the particle. With glow they only give light, like a laser.
Shader "SolAR/Puff"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Ragged("Ragged", Range(0, 1)) = .5
        _Glow("Gives light", Range(0, 1)) = 0
        [Toggle] _IsBeam("A beam, only soft at its sides", Float) = 0
        [HideInInspector] _Color("Color", Color) = (1, 1, 1, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" "PreviewType" = "Plane" }

        Pass
        {
            Blend One OneMinusSrcAlpha, Zero One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Gale.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Ragged;
                half _Glow;
                half _IsBeam;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                half4 color : COLOR;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
                float2 uv : TEXCOORD0;
                float2 seed : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.color = input.color * _Color;
                output.uv = input.uv;
                output.seed = input.color.a;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float2 fromMiddle = input.uv * 2 - 1;
                fromMiddle.x *= 1 - _IsBeam;
                half spot = saturate(1 - dot(fromMiddle, fromMiddle));
                half noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.uv * .23 + input.seed).r;
                half alpha = spot * spot * lerp(1, saturate(noise * 1.7h - .15h), _Ragged) * input.color.a;
                half3 color = lerp(Dusk(input.color.rgb), input.color.rgb, _Glow);
                return half4(color * alpha, alpha * (1 - _Glow));
            }
            ENDHLSL
        }
    }
}
