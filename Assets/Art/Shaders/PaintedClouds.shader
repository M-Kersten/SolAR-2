// Painted clouds around the player, laid over a sheet that is as far away as the clouds are. The origin of the sheet is the
// point that the picture was painted from. Thick clouds use it solid, so nothing behind them is drawn. The edges are see-through.
Shader "SolAR/Painted Clouds"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Toggle(_EDGE)] _IsEdge("See-through", Float) = 0
        [NoScaleOffset] _Cover("How thick the clouds are (red)", 2D) = "white" {}
        [Header(Drifting past)]
        _Drift("Metres in one round", Vector) = (.7, 0, 0, 0)
        _DriftRound("Round (seconds)", Float) = 20
        [Header(Lightning)]
        [Toggle(_LIGHTNING)] _HasLightning("It lights up the clouds", Float) = 0
        [NoScaleOffset] _Strikes("Four strikes (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Shadow that moves)]
        [Toggle(_SUNLIGHT)] _HasSunlight("The sun comes and goes", Float) = 0
        [NoScaleOffset] _Sunlight("Sunlight (alpha = when)", 2D) = "black" {}
        [HideInInspector] _Source("Source", Float) = 1
        [HideInInspector] _Target("Target", Float) = 0
        [HideInInspector] _Depth("Depth", Float) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_Source] [_Target]
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite [_Depth]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _EDGE
            #pragma shader_feature_local_fragment _ _LIGHTNING _SUNLIGHT
            #include "Painting.hlsl"

            TEXTURE2D(_Cover);
            SAMPLER(sampler_Cover);
            float3 _Drift;
            float _DriftRound;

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
                // The clouds move in metres, not in degrees, so near ones pass faster than far ones. Two copies take turns:
                // before one is pulled too far out of shape, the other takes over, and it starts again unseen
                float first = frac(_Time.y / _DriftRound);
                float second = frac(first + .5);
                half swap = abs(2 * first - 1);
                float2 firstPlace = PlaceInPainting(input.fromPainter - _Drift * (first - .5));
                float2 secondPlace = PlaceInPainting(input.fromPainter - _Drift * (second - .5));

                half4 color = 1;
                color.rgb = lerp(SAMPLE_TEXTURE2D(_Painting, sampler_Painting, firstPlace).rgb,
                    SAMPLE_TEXTURE2D(_Painting, sampler_Painting, secondPlace).rgb, swap);
                #if defined(_LIGHTNING)
                color.rgb += lerp(SampleStrikes(firstPlace), SampleStrikes(secondPlace), swap);
                #elif defined(_SUNLIGHT)
                color.rgb += lerp(SampleSunlight(firstPlace), SampleSunlight(secondPlace), swap);
                #endif
                #if defined(_EDGE)
                color.a = lerp(SAMPLE_TEXTURE2D(_Cover, sampler_Cover, firstPlace).r,
                    SAMPLE_TEXTURE2D(_Cover, sampler_Cover, secondPlace).r, swap);
                #endif
                return color;
            }
            ENDHLSL
        }
    }
}
