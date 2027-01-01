// The painted ground right around the player. Real objects throw their shadow on it, as dark as the shadows in the painting.
Shader "SolAR/Painted Ground"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Shade("Light In A Shadow", Color) = (.14, .14, .14, 1)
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
        [Header(Things that move over the ground)]
        [Toggle(_BALLS)] _HasBalls("Balls that lie on it", Float) = 0
        [Header(Plants)]
        [Toggle(_SWAY)] _Sways("Sways: the alpha of the corners says how much", Float) = 0
        _Sway("How far a tip goes (XYZ, metres), and how often in a second (W)", Vector) = (.05, 0, .02, .3)
        _SwayWave("From one gust to the next (metres)", Float) = 5
        [Header(Snow)]
        [Toggle(_GLITTER)] _Glitters("Crystals of snow that light up one by one", Float) = 0
        [Toggle(_OPPOSITION)] _HasOpposition("Dust that shines back at the Sun, without air", Float) = 0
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
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma shader_feature_local_fragment _LIGHTNING
            #pragma shader_feature_local_fragment _SUNRISE
            #pragma shader_feature_local_fragment _BALLS
            #pragma shader_feature_local_fragment _MIRROR
            #pragma shader_feature_local_fragment _LANTERNS
            #pragma shader_feature_local_fragment _SEALIGHT
            #pragma shader_feature_local_fragment _GLITTER
            #pragma shader_feature_local_fragment _OPPOSITION
            #pragma shader_feature_local_vertex _SWAY
            #include "Painting.hlsl"
            #include "SeaLight.hlsl"
            #include "Sunlight.hlsl"
            #include "ContactShade.hlsl"
            #include "LanternLight.hlsl"
            #if defined(_SUNRISE)
            #include "Sunrise.hlsl"
            #endif

            CBUFFER_START(UnityPerMaterial)
                half4 _Shade;
                half _LanternGain;
            CBUFFER_END

            /// Two balls on the ground: the middle in xyz, and the radius. Set by SnowmanView
            float4 _FirstBall;
            float4 _SecondBall;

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
                float3 positionWS : TEXCOORD1;
                float4 shadowPlace : TEXCOORD2;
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
                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.shadowPlace = ShadowPlace(output.positionWS);
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            #if defined(_GLITTER)
            /// Flat ice crystals mirror the moon and the nearest lantern, each to its own side. So every step of the head, and even every eye, finds
            /// others: that is what makes snow glitter
            half3 Glitter(float3 place, float3 positionWS, half moonlight)
            {
                float3 toEye = TransformWorldToObject(GetCameraPositionWS()) - place;
                float away = length(toEye);
                half3 shine = 0;
                UNITY_BRANCH
                if (away < 9)
                {
                    float2 cell = floor(place.xz / .013);
                    float3 dice = frac(sin(float3(dot(cell, float2(127.1, 311.7)), dot(cell, float2(269.5, 183.3)), dot(cell, float2(419.2, 371.9)))) * 43758.5453);
                    float3 facet = normalize(float3(dice.x - .5, .8, dice.y - .5));
                    toEye /= away;
                    // The lanterns stand on the corners of the deck, 1.05 m from its middle
                    float3 toLamp = float3(place.x < 0 ? -1.05 : 1.05, -.55, place.z < 0 ? -1.05 : 1.05) - place;
                    float lampAway = dot(toLamp, toLamp);
                    float3 toMoon = TransformWorldToObjectDir(_MainLightPosition.xyz);
                    half warm = pow(saturate(dot(reflect(-toLamp * rsqrt(lampAway), facet), toEye)), 160) / (lampAway + .6);
                    half cold = pow(saturate(dot(reflect(-toMoon, facet), toEye)), 160) * moonlight;
                    // In the middle of its square, as small as a grain
                    float2 inside = frac(place.xz / .013) - .5;
                    half grain = saturate(1.35 - dot(inside, inside) * 9) * step(.5, dice.z);
                    shine = (half3(1, .56h, .2h) * warm * 7 + half3(.55h, .8h, 1) * cold * 1.9h) * grain * smoothstep(9, 2.5, away);
                }

                return shine;
            }
            #endif

            half4 Fragment(Varyings input) : SV_Target
            {
                // Without this both eyes would get the glitter of the left one
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half light = SunInPlace(input.shadowPlace);
                half3 color = AtNight(SamplePainting(input.fromPainter)) * lerp(_Shade.rgb, 1, light) * ContactShade(input.positionWS);
                #if defined(_SUNRISE)
                half4 morning = SampleMorning(PlaceInPainting(input.fromPainter));
                color = color * SunriseReach(morning) + SunriseNight(morning) * ContactShade(input.positionWS);
                #endif
                #if defined(_BALLS)
                color *= (1 - UNDER_A_BALL * ShadeOf(_FirstBall, input.positionWS)) * (1 - UNDER_A_BALL * ShadeOf(_SecondBall, input.positionWS));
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
                #if defined(_OPPOSITION)
                // Around the shadow of your own head every grain hides its own shadow, so there the dust is brighter
                float3 toEye = normalize(GetCameraPositionWS() - input.positionWS);
                color *= 1 + .5h * (half)exp((dot(toEye, _MainLightPosition.xyz) - 1) * 500);
                #endif
                #if defined(_GLITTER)
                color += Glitter(input.fromPainter, input.positionWS, light);
                #endif
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
