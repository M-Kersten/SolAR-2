// The sky at the pole of Uranus, as a skybox. See LongDay.hlsl
Shader "SolAR/Long Day Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("The stars (360 degrees)", 2D) = "black" {}
    }

    SubShader
    {
        Tags { "RenderType" = "Background" "Queue" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "LongDay.hlsl"

            /// How far the place is turned to face the player, in radians. A skybox has no transform. Set by PaintedPlaceView.
            float _PaintingTurn;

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
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float3 direction = input.positionOS.xyz;
                output.fromPainter = float3(direction.x * turnCosine - direction.z * turnSine, direction.y, direction.x * turnSine + direction.z * turnCosine);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(LikeFilm(LongDaySky(input.fromPainter, input.positionCS.xy)), 1);
            }
            ENDHLSL
        }
    }
}
