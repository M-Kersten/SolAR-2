// The cliff of Miranda. Its painting lies on a shape of its own, so that it can go up past a deck that falls. Close by it gets the fine grain that the
// painting has no room for, and crystals in the ice glint while they come past.
Shader "SolAR/Ice Wall"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting of the cliff", 2D) = "grey" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Grain("How rough it is close by", Range(0, 2)) = .42
        [HDR] _Glint("Light of a crystal that glints", Color) = (1.1, 1.15, 1.2, 1)
        _Reach("How far away the player still sees that, in metres", Float) = 16
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Painting);
            SAMPLER(sampler_Painting);
            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);
            half _Grain;
            half3 _Glint;
            float _Reach;

            /// In every metre. The player sees one of them about 3 pixels wide, because a smaller one would only flicker
            static const float Crystals = 84;
            /// The part of them that is large and smooth enough
            static const float Smooth = .035;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                /// On the ice itself, in metres
                float3 place : TEXCOORD1;
                float3 toPlayer : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Chance(float2 cell)
            {
                float3 p = frac(float3(cell.xyx) * .1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            /// Between both eyes, so that they see the same crystals
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 place = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(place);
                output.uv = input.uv;
                output.place = input.positionOS.xyz;
                output.toPlayer = PlayerPosition() - place;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 color = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, input.uv).rgb;
                float away = length(input.toPlayer);

                UNITY_BRANCH
                if (away < _Reach)
                {
                    half near = smoothstep(_Reach, _Reach * .3, away);
                    // On top it lies flat, and beside the deck it stands up
                    float2 side = float2(input.place.z, input.place.y + input.place.x * .7);
                    half rough = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, side * float2(7.3, 5.1)).r + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, side * float2(2.3, .9) + .37).r - 1;
                    color *= 1 + rough * _Grain * near;

                    float2 crystal = side * Crystals;
                    float2 cell = floor(crystal);
                    float2 aside = crystal - cell - .5;
                    float chance = Chance(cell);
                    // Every crystal lies in its own way, so each of them shines at another moment
                    float3 way = input.toPlayer / away;
                    half turn = dot(way, float3(2.1, 3.7, 1.9)) + chance * 9;
                    half shine = pow(abs(sin(turn * PI)), 48) * step(1 - Smooth, Chance(cell + 71)) * saturate(1.2 - 5 * dot(aside, aside));
                    color += shine * near * _Glint * smoothstep(.10h, .45h, color.g);
                }

                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
