// The far layer of a painted place, as a skybox: everything that is too far away to move when the player leans.
Shader "SolAR/Painted Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Header(Clouds)]
        [Toggle(_WIND)] _HasWind("They stream", Float) = 0
        [NoScaleOffset] _Wind("Wind (red = right, green = up)", 2D) = "grey" {}
        _WindReach("Reach (parts of the picture)", Float) = .007
        _WindRound("Round (seconds)", Float) = 26
        [Header(Lightning)]
        [Toggle(_LIGHTNING)] _HasLightning("It lights up the clouds", Float) = 0
        [NoScaleOffset] _Strikes("Four strikes (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Shadow that moves)]
        [Toggle(_SUNLIGHT)] _HasSunlight("The sun comes and goes", Float) = 0
        [NoScaleOffset] _Sunlight("Sunlight (alpha = when)", 2D) = "black" {}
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
            #pragma shader_feature_local_fragment _WIND
            #pragma shader_feature_local_fragment _ _LIGHTNING _SUNLIGHT
            #include "Painting.hlsl"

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
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float3 direction = input.positionOS.xyz;
                output.fromPainter = float3(direction.x * turnCosine - direction.z * turnSine, direction.y, direction.x * turnSine + direction.z * turnCosine);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                #if defined(_WIND)
                half3 color = SampleStreamingPainting(input.fromPainter);
                #else
                half3 color = SamplePainting(input.fromPainter);
                #endif

                #if defined(_LIGHTNING)
                color += SampleStrikes(PlaceInPainting(input.fromPainter));
                #elif defined(_SUNLIGHT)
                color += SampleSunlight(PlaceInPainting(input.fromPainter));
                #endif
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
