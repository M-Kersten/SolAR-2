// Lays a painting of 360 degrees over simple shapes, like a slide projector. The origin of the shapes is the point that
// the picture was painted from, so a direction in the picture is simply a place on the shape. Never use the camera for
// that: near things would then no longer move in front of far ones when the player leans.
Shader "SolAR/Painted"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Header(Light that comes and goes)]
        [Toggle(_LIGHTNING)] _HasLightning("Lightning, or lava", Float) = 0
        [NoScaleOffset] _Strikes("Light of four sources (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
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
            #pragma shader_feature_local_fragment _LIGHTNING
            #include "Painting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 color = SamplePainting(input.fromPainter);
                #if defined(_LIGHTNING)
                color += SampleStrikes(PlaceInPainting(input.fromPainter));
                #endif
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
