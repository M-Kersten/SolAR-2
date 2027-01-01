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
        [Header(Light of the mirror)]
        [Toggle(_MIRROR)] _HasMirrorLight("Can be lit by the mirror of the robot", Float) = 0
        [NoScaleOffset] _Lit("The dark part, with light on it (RGB) and ice (A)", 2D) = "black" {}
        _LitPart("Where that is in the painting (X Y Width Height)", Vector) = (0, 0, 1, 1)
        [Toggle(_SEALIGHT)] _HasSeaLight("On the bottom of the sea: lit by a lamp and a sunbeam. The lit picture is of the whole place", Float) = 0
        [Header(Sun that comes up)]
        [Toggle(_SUNRISE)] _HasSunrise("It comes up over the painting, on a world without air", Float) = 0
        [NoScaleOffset] _Morning("Height of the first light (R), how much at once (G), night (B)", 2D) = "black" {}
        [Header(Lanterns on the deck)]
        [Toggle(_LANTERNS)] _HasLanterns("Lit by the lanterns of the deck", Float) = 0
        _LanternGain("How much brighter that makes it. In a dark painting more", Float) = 1
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Hidden side (off for thin things, like a flag)", Float) = 2
        [Header(Plants)]
        [Toggle(_SWAY)] _Sways("Sways: the alpha of the corners says how much", Float) = 0
        _Sway("How far a tip goes (XYZ, metres), and how often in a second (W)", Vector) = (.05, 0, .02, .3)
        _SwayWave("From one gust to the next (metres)", Float) = 5
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _LIGHTNING
            #pragma shader_feature_local_fragment _SUNRISE
            #pragma shader_feature_local _MIRROR
            #pragma shader_feature_local _LANTERNS
            #pragma shader_feature_local _SEALIGHT
            #pragma shader_feature_local_vertex _SWAY
            #include "Painting.hlsl"
            #include "SeaLight.hlsl"
            #if defined(_LANTERNS)
            #include "LanternLight.hlsl"
            half _LanternGain;
            #endif
            #if defined(_SUNRISE)
            #include "Sunrise.hlsl"
            #endif

            struct Attributes
            {
                float4 positionOS : POSITION;
                #if defined(_SWAY)
                half4 color : COLOR;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                #if defined(_MIRROR) || defined(_LANTERNS) || defined(_SEALIGHT)
                float3 positionWS : TEXCOORD1;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                #if defined(_SWAY)
                place += SwayAt(place, input.color.a);
                #endif
                output.positionCS = TransformObjectToHClip(place);
                // The picture stays on the plant: that part of the painting was made for where it is without wind
                output.fromPainter = input.positionOS.xyz;
                #if defined(_MIRROR) || defined(_LANTERNS) || defined(_SEALIGHT)
                output.positionWS = TransformObjectToWorld(place);
                #endif
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 color = AtNight(SamplePainting(input.fromPainter));
                #if defined(_SUNRISE)
                half4 morning = SampleMorning(PlaceInPainting(input.fromPainter));
                color = color * SunriseReach(morning) + SunriseNight(morning);
                #endif
                #if defined(_LANTERNS)
                color *= WithoutLanterns(input.positionWS) + _LanternGain * LanternsOnGround(input.positionWS);
                #endif
                #if defined(_LIGHTNING)
                color += SampleStrikes(PlaceInPainting(input.fromPainter));
                #endif
                #if defined(_MIRROR)
                color += SampleMirrorLight(PlaceInPainting(input.fromPainter), input.positionWS, color);
                #endif
                #if defined(_SEALIGHT)
                half3 lit = 0;
                // The same for every pixel, so the picture costs nothing for as long as the lamp is in its holder
                UNITY_BRANCH
                if (_MirrorPlace.w > 0)
                    lit = SAMPLE_TEXTURE2D(_Lit, sampler_Lit, PlaceInPainting(input.fromPainter)).rgb;
                color = InSeaLight(color, lit, input.positionWS);
                #endif
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
