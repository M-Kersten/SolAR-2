// A moon above the clouds at the pole of Uranus. By day only its light side can be seen, like that of our own Moon. LongDayView says where the Sun is.
Shader "SolAR/Day Moon"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map (360 x 180 degrees)", 2D) = "white" {}
        _Light("How bright it is", Range(0, 3)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Painting);
            SAMPLER(sampler_Painting);
            half _Light;
            /// From the painting: it doesn't turn, and neither does the moon
            float4 _LongDaySun;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normal : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.normal = input.normalOS;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float3 normal = normalize(input.normal);
                float2 place = float2(atan2(normal.x, normal.z) * INV_TWO_PI + .5, asin(clamp(normal.y, -1, 1)) * INV_PI + .5);
                half light = saturate(dot(normal, _LongDaySun.xyz) * 1.1h + .02h);
                return half4(SAMPLE_TEXTURE2D_LOD(_Painting, sampler_Painting, place, 1).rgb * (light * _Light), 0);
            }
            ENDHLSL
        }
    }
}
