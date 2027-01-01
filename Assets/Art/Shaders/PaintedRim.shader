// A narrow rim of sky around the trees and rocks of a painted place. The painting has them on its sky as well, and when the player leans, that copy
// would come out from behind the real tree like a ghost. The rim moves along with the tree and covers it. It is drawn as far away as the
// sky itself, so it never hides anything real, and before the stars, so those shine through it.
Shader "SolAR/Painted Rim"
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
        [Header(Evening that becomes night)]
        [Toggle(_NIGHT)] _HasNight("It gets dark", Float) = 0
        [NoScaleOffset] _NightSky("Sky at night (alpha = where there is sky)", 2D) = "black" {}
        [Header(Sun that comes up)]
        [Toggle(_SUNRISE)] _HasSunrise("It comes up over the painting, on a world without air", Float) = 0
        [NoScaleOffset] _Morning("Height of the first light (R), how much at once (G), night (B)", 2D) = "black" {}
        [Header(Fire of a rocket)]
        [Toggle(_FIRE)] _HasFire("It lights up the air", Float) = 0
        _FireAirColor("Color", Vector) = (.80, .33, .10, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-110" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        ZWrite Off

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _WIND
            #pragma shader_feature_local_fragment _ _LIGHTNING _SUNLIGHT _NIGHT _SUNRISE
            #pragma shader_feature_local_fragment _FIRE
            #include "PaintedSky.hlsl"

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
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(SamplePaintedSky(input.fromPainter, input.positionCS.xy), 1);
            }
            ENDHLSL
        }
    }
}
