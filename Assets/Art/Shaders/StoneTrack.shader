// The track of a stone that rolled down a slope: a shallow furrow, that comes behind the stone. The sun stands behind it, so the side
// away from the player is dark, and the side close to them catches the light. It only makes the ground darker or lighter, so in the
// shadow a track stays black.
Shader "SolAR/Stone Track"
{
    Properties
    {
        _Darker("How much darker the far side is", Range(0, 1)) = .6
        _Lighter("How much lighter the close side is", Range(0, 1)) = .35
        [HideInInspector] _Passed("Seconds since the stone came loose", Float) = 0
    }

    SubShader
    {
        // After the ground, and before all dust
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // What is there, times (1 + rgb - (1 - a))
            Blend DstColor SrcAlpha, Zero One
            ZWrite Off
            Cull Off
            Offset -2, -2

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half _Darker;
                half _Lighter;
                float _Passed;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Across the track (1 is on the side of the player), when the stone was here, and how deep it was in the dust
                float3 about : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 about : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.about = input.about;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half across = input.about.x;
                half there = saturate((_Passed - input.about.y) * 8) * saturate(input.about.z);
                half dark = smoothstep(-1, -.6h, across) * (1 - smoothstep(-.1h, .25h, across)) * _Darker;
                half lit = smoothstep(.1h, .4h, across) * (1 - smoothstep(.6h, 1, across)) * _Lighter;
                return half4((lit * there).xxx, 1 - dark * there);
            }
            ENDHLSL
        }
    }
}
