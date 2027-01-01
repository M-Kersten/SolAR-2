// Fine dust that creeps over the ground with the wind. Venus has air as thick as water in a pan, so a wind that is slower than walking takes
// dust along. It slides between the rocks and hides their feet for a moment. One mesh of flat squares: every one crosses the land in its own
// lane, turned to the player, and starts again when it is gone. Everything happens per corner.
Shader "SolAR/Low Dust"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Four wisps", 2D) = "white" {}
        _Color("Color, And How Thick (A)", Color) = (.36, .20, .062, .55)
        _Heading("Where The Wind Goes To (X Z), Slowest And Fastest (metres per second)", Vector) = (1, .3, .35, .57)
        _Land("Length And Width Of The Land It Crosses (metres)", Vector) = (34, 26, 0, 0)
        _Size("Narrowest, Widest (metres), Lowest And Highest Compared To That", Vector) = (2.6, 5.6, .15, .25)
        _NearFade("Gone At, Whole From (metres)", Vector) = (2.4, 4.6, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float4 _Heading;
                float4 _Land;
                float4 _Size;
                float4 _NearFade;
            CBUFFER_END

            /// The part of its way in which it comes and goes
            static const float Ends = .16;
            /// Its lower edge is empty, so that part goes into the ground
            static const float Sunk = .22;

            struct Attributes
            {
                /// Its lane, where it starts, and how fast it is, from 0 to 1
                float4 positionOS : POSITION;
                /// The corner of the square, its size from 0 to 1, and which wisp
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half seen : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes, or a wisp would be turned differently for each of them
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

                float2 wind = normalize(_Heading.xy);
                float along = frac(input.positionOS.y + _Time.y * lerp(_Heading.z, _Heading.w, input.positionOS.z) / _Land.x);
                float2 place = wind * ((along - .5) * _Land.x) + float2(wind.y, -wind.x) * ((input.positionOS.x - .5) * _Land.y);
                float wide = lerp(_Size.x, _Size.y, input.corner.z);
                float high = wide * lerp(_Size.z, _Size.w, frac(input.corner.z * 7.7));
                float3 foot = TransformObjectToWorld(float3(place.x, 0, place.y));

                float3 toPlayer = PlayerPosition() - foot;
                float away = length(toPlayer.xz);
                float3 right = normalize(float3(-toPlayer.z, 0, toPlayer.x) + float3(1e-4, 0, 0));
                float3 position = foot + right * (input.corner.x * wide * .5) + float3(0, (input.corner.y * .5 + .5 - Sunk) * high, 0);

                output.positionCS = TransformWorldToHClip(position);
                float kind = floor(input.corner.w * 3.99);
                output.uv = (input.corner.xy * .5 + .5 + float2(fmod(kind, 2), floor(kind / 2))) * .5;
                output.seen = _Color.a * saturate(min(along, 1 - along) / Ends) * smoothstep(_NearFade.x, _NearFade.y, away);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 wisp = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                return half4(wisp.rgb * _Color.rgb, wisp.a * input.seen);
            }
            ENDHLSL
        }
    }
}
