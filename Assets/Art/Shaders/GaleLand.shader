// The painted land of Gale crater. Around every place where the player can stand lies a sharp picture, around that a softer
// one of the whole riverbed, and another for the rest of the crater. Everything is already lit in the painting, so here
// come only the shadows of who moves, the grains of sand, the evening, and the air in between.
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
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma shader_feature_local _KIND_SHEET _KIND_NEAR _KIND_FAR _KIND_SKIN
            #include "Gale.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            // Of the picture of the riverbed, before the picture of the whole crater takes over
            #define EDGE .03
            #define NEAR_EDGE .1

            CBUFFER_START(UnityPerMaterial)
                float4 _Place;
                float4 _Corner;
            CBUFFER_END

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
                float2 place : TEXCOORD1; // from above, in metres. For a skin: on the skin
                half2 air : TEXCOORD2;    // how much air there is in between, and how clear the grains of sand are
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                #if defined(_KIND_SKIN)
                output.place = input.uv;
                #else
                output.place = input.positionOS.xz;
                #endif
                output.air = half2(AirTo(output.positionWS), exp(-distance(output.positionWS, GetCameraPositionWS()) / 26));
                return output;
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
                half3 color = SAMPLE_TEXTURE2D(_Skin, sampler_Skin, input.place).rgb;
                #else

                float2 fromMiddle = input.place - _Place.xy;
                half3 noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.place / 4.1).rgb;

                // The picture of the crater is not that sharp, so there are clouds of dust over it
                #if defined(_KIND_FAR) || defined(_KIND_SHEET)
                half clouds = .8h + .4h * SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.place / 8.9).r;
                #endif
                #if defined(_KIND_FAR)
                half3 color = SAMPLE_TEXTURE2D(_Far, sampler_Far, fromMiddle / (2 * _Place.w) + .5).rgb * clouds;
                #else

                float2 onMap = fromMiddle / (2 * _Place.z) + .5;
                half3 color = SAMPLE_TEXTURE2D(_Map, sampler_Map, onMap).rgb;
                #if defined(_KIND_SHEET)
                half inside = Inside(onMap, EDGE);
                UNITY_BRANCH
                if (inside < 1)
                    color = lerp(SAMPLE_TEXTURE2D_LOD(_Far, sampler_Far, fromMiddle / (2 * _Place.w) + .5, 0).rgb * clouds, color, inside);
                #endif
                #endif

                color *= 1 + .5h * (noise.g - .5h) * input.air.y;
                #if defined(_KIND_NEAR)
                float2 onNear = (input.place - _Corner.xy) / _Corner.z;
                color = lerp(color, SAMPLE_TEXTURE2D(_Near, sampler_Near, onNear).rgb * (1 + .16h * (noise.g - .5h)), Inside(onNear, NEAR_EDGE));
                #endif

                #if !defined(_KIND_FAR)
                // The painted light in a shadow is what comes from the sky
                half sun = GetMainLight(TransformWorldToShadowCoord(input.positionWS)).shadowAttenuation;
                color *= lerp(half3(.36, .33, .35), 1, sun);
                #endif
                #endif

                return half4(lerp(Dusk(color), GaleAir(), input.air.x), 1);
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
