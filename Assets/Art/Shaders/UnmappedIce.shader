// The painted ice of the plain that is on no good map. A paper one stands on it, and as long as that is there it takes light away.
Shader "SolAR/Unmapped Ice"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Shade("Light In A Shadow", Color) = (.27, .32, .36, 1)
        _Paper("How much of the map is there", Range(0, 1)) = 1
    }

    SubShader
    {
        // After the things that stand in front of it: what they hide, the ground doesn't have to work out
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            half4 _Shade;
            half _Paper;

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Red: how much of the sun the map takes away. Green: how much of the sky
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                half2 less : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                output.less = input.color.rg * _Paper;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 color = SamplePainting(input.fromPainter);
                return half4(color * lerp(1, _Shade.rgb, input.less.x) * (1 - .55h * input.less.y), 1);
            }
            ENDHLSL
        }
    }
}
