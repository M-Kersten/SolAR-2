// The painted land of Gale crater. Around every place where the player can stand lies a sharp picture, around that a softer
// one of the whole riverbed, and another for the rest of the crater. Everything is already lit in the painting, so here
// come only the shadows of who moves, the grains of sand, the evening, and the air in between. The wind lets some sand run low
// over the ground, and sand that it blew against things covers the picture.
Shader "SolAR/Gale Land"
{
    Properties
    {
        [KeywordEnum(Sheet, Near, Far, Skin)] _Kind("Which part of the land", Float) = 0
        [NoScaleOffset] _Map("Riverbed, from above", 2D) = "grey" {}
        [NoScaleOffset] _Far("Crater, from above", 2D) = "grey" {}
        [NoScaleOffset] _Near("Around the player, from above", 2D) = "grey" {}
        [NoScaleOffset] _Skin("Laid on the shape", 2D) = "grey" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Place("Riverbed (middle X, middle Z, half, half of the crater)", Vector) = (-5, 45, 80, 1000)
        _Corner("Around the player (corner X, corner Z, size)", Vector) = (0, 0, 14, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma shader_feature_local _KIND_SHEET _KIND_NEAR _KIND_FAR _KIND_SKIN
            #include "Gale.hlsl"
            #include "Sunlight.hlsl"
            #include "ContactShade.hlsl"

            // Of the picture of the riverbed, before the picture of the whole crater takes over
            #define EDGE .03
            #define NEAR_EDGE .1

            // Loose sand on flat ground in the sun, as it is in the pictures
            static const half3 SandColor = half3(.232, .078, .032);
            // The sand that runs with the wind: how high above the ground, how far you see it (both in metres), and how clear it is
            static const float RunningHigh = .07;
            static const float RunningFar = 42;
            static const half RunningClear = .34h;
            // One drawn pixel, in pixels of the picture of the streaks, for every metre away. Seen flat it is somewhat more
            static const float RunningBlur = .75;
            // How long and how wide the streaks are, in metres. The painted waves lie right across the wind: short streaks make a quilt with them
            static const float2 RunningStreak = float2(17, 2);
            /// A shadow: what is left there comes from the sky
            static const half3 InShadow = half3(.36, .33, .35);

            /// The shadow of a dust devil, set by WhirlwindView: the place of its foot, how high it is, and how dark
            float4 _DevilShade;

            CBUFFER_START(UnityPerMaterial)
                float4 _Place;
                float4 _Corner;
            CBUFFER_END

            // The noise lies flat on the ground too. Seen from the side the sampler of the picture looks it up four times, to keep it sharp in the
            // distance, but there nobody sees single grains
            SAMPLER(sampler_trilinear_repeat);

            TEXTURE2D(_Map);
            SAMPLER(sampler_Map);
            TEXTURE2D(_Far);
            SAMPLER(sampler_Far);
            TEXTURE2D(_Near);
            SAMPLER(sampler_Near);
            TEXTURE2D(_Skin);
            SAMPLER(sampler_Skin);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float4 place : TEXCOORD1; // from above, in metres. For a skin: on the skin. In ZW the place in the sand that runs with the wind
                half4 air : TEXCOORD2;    // the light of the air in between, and what is left of the light of the land
                half4 wind : TEXCOORD3;   // how clear the grains of sand are, how light it is under the dust high in the air, how much sand runs here, and how small its picture is
                half2 sand : TEXCOORD4;   // how much sand lies on the picture, and how much more light it gets than the ground had
                #if !defined(_KIND_SKIN) && !defined(_KIND_FAR)
                float4 shadowPlace : TEXCOORD5;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// Where the ground is in the streaks of sand that run with the wind. They float a bit above the ground, so for two eyes they are
            /// loose from it. The corners of the land are at most a metre apart, and that is close enough for this
            float2 InRunningSand(float3 positionWS)
            {
                float3 toEye = GetCameraPositionWS() - positionWS;
                float2 place = positionWS.xz + toEye.xz * min(RunningHigh / max(toEye.y, .1), .3);
                float along = dot(place, WindWay), aside = dot(place, float2(WindWay.y, -WindWay.x));
                // The streaks bend around what stands there
                aside += .16 * sin(along * .8 - _Time.y * .5) + .07 * sin(along * 2.1 + aside * 1.3);
                return float2(along - _Time.y * 1.5, aside) / RunningStreak;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                #if defined(_KIND_SKIN)
                output.place = float4(input.uv, 0, 0);
                output.sand = half2(0, 1);
                #else
                output.sand = half2(input.uv.x, 1 + input.uv.y);
                output.place = float4(input.positionOS.xz, 0, 0);
                #endif
                float away = distance(output.positionWS, GetCameraPositionWS());
                output.air = AirBetween(output.positionWS);
                #if !defined(_KIND_SKIN) && !defined(_KIND_FAR)
                output.shadowPlace = ShadowPlace(output.positionWS);
                #endif
                output.wind = half4(exp(-away / 26), HighDust(output.positionWS), 0, 0);
                #if defined(_KIND_NEAR) || defined(_KIND_SHEET)
                // It comes in gusts that go over the land
                half gust = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, (output.positionWS.xz - WindWay * (_Time.y * 1.9)) / 61, 2).r;
                output.wind.z = smoothstep(.40, .62, gust) * smoothstep(RunningFar, RunningFar * .4, away) * RunningClear;
                // Only a part of the ground has it, so it has to say itself how small the picture is that it takes
                output.wind.w = clamp(log2(away * RunningBlur), 0, 6);
                output.place.zw = InRunningSand(output.positionWS);
                #endif
                return output;
            }

            /// The shadow of a dust devil is long, soft and thin
            half DevilShade(float3 positionWS)
            {
                float2 fromSun = -normalize(_MainLightPosition.xz);
                float2 way = positionWS.xz - _DevilShade.xy;
                float along = dot(way, fromSun), aside = abs(dot(way, float2(fromSun.y, -fromSun.x)));
                half soft = smoothstep(1.9 + max(along, 0) * .05, .2, aside) * smoothstep(-1.4, .8, along) * exp(-max(along, 0) / (_DevilShade.z * 1.6));
                return soft * _DevilShade.w;
            }

            /// 1 in the middle of a picture, 0 at its edges
            half Inside(float2 place, float soft)
            {
                float2 room = min(place, 1 - place);
                return smoothstep(0, soft, min(room.x, room.y));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                #if defined(_KIND_SKIN)
                half3 color = SAMPLE_TEXTURE2D(_Skin, sampler_Skin, input.place.xy).rgb * input.wind.y;
                #else

                float2 fromMiddle = input.place.xy - _Place.xy;
                float2 onMap = fromMiddle / (2 * _Place.z) + .5;

                #if defined(_KIND_NEAR)
                // Grains of sand as small as they are
                float2 onNear = (input.place.xy - _Corner.xy) / _Corner.z;
                half grains = SAMPLE_TEXTURE2D(_Noise, sampler_trilinear_repeat, input.place.xy / 1.3).g - .5h;
                half3 color = SAMPLE_TEXTURE2D(_Near, sampler_Near, onNear).rgb * (1 + .26h * grains);
                // Under the rocks it was too dark to paint anything. Between the rocks and the ground there is always a bit of that to be seen
                color = lerp(SandColor * .30h, color, smoothstep(.004h, .016h, color.r));
                half inside = Inside(onNear, NEAR_EDGE);
                UNITY_BRANCH
                if (inside < 1)
                {
                    half3 around = SAMPLE_TEXTURE2D_LOD(_Map, sampler_Map, onMap, 0).rgb;
                    around *= 1 + .5h * (SAMPLE_TEXTURE2D_LOD(_Noise, sampler_trilinear_repeat, input.place.xy / 4.1, 0).g - .5h) * input.wind.x;
                    color = lerp(around, color, inside);
                }
                #else

                half grains = SAMPLE_TEXTURE2D(_Noise, sampler_trilinear_repeat, input.place.xy / 4.1).g - .5h;
                // The picture of the crater is not that sharp, so there are clouds of dust over it
                float2 inClouds = input.place.xy / 8.9;
                #if defined(_KIND_FAR)
                half clouds = .8h + .4h * SAMPLE_TEXTURE2D(_Noise, sampler_trilinear_repeat, inClouds).r;
                half3 color = SAMPLE_TEXTURE2D(_Far, sampler_Far, fromMiddle / (2 * _Place.w) + .5).rgb * clouds;
                #else
                half3 color = SAMPLE_TEXTURE2D(_Map, sampler_Map, onMap).rgb;
                half inside = Inside(onMap, EDGE);
                // How much a pixel covers has to be known before it is sure that somebody asks
                float2 right = ddx(inClouds), up = ddy(inClouds);
                UNITY_BRANCH
                if (inside < 1)
                {
                    half clouds = .8h + .4h * SAMPLE_TEXTURE2D_GRAD(_Noise, sampler_trilinear_repeat, inClouds, right, up).r;
                    color = lerp(SAMPLE_TEXTURE2D_LOD(_Far, sampler_Far, fromMiddle / (2 * _Place.w) + .5, 0).rgb * clouds, color, inside);
                }
                #endif
                color *= 1 + .5h * grains * input.wind.x;
                #endif

                #if !defined(_KIND_FAR)
                color = lerp(color, SandColor * (1 + .5h * grains), input.sand.x) * input.sand.y;
                half sun = SunInPlace(input.shadowPlace);
                UNITY_BRANCH
                if (_DevilShade.w > 0)
                    sun *= 1 - DevilShade(input.positionWS);
                color *= lerp(InShadow, 1, sun) * ContactShade(input.positionWS);
                UNITY_BRANCH
                if (input.wind.z > .004h)
                {
                    half streaks = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_trilinear_repeat, input.place.zw, input.wind.w).r;
                    // As light as the ground that it runs over: nobody knows where there is a painted shadow
                    half ground = dot(color, half3(.3h, .55h, .15h));
                    color = lerp(color, half3(2.02h, .84h, .39h) * (ground + .012h) * 1.25h, smoothstep(.36h, .92h, streaks) * input.wind.z);
                }
                #endif
                color *= input.wind.y;
                #endif

                return half4(Dusk(color) * input.air.a + input.air.rgb, 1);
            }
            ENDHLSL
        }

        // Some effects of URP draw the depth first
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R

            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Place;
                float4 _Corner;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half Fragment(Varyings input) : SV_Target { return input.positionCS.z; }
            ENDHLSL
        }
    }
}
