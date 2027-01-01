// The gas between the dust that the planets are born from. It is one flat disk around the sun, that turns faster near the
// middle. Each planet leaves a dark ring in it, as astronomers see around young stars. In the end the wind of the sun
// blows it away, from the inside out. It only adds light, like the dust.
Shader "SolAR/Star Gas"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Brightness("Brightness", Range(0, 2)) = .5
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "StarDust.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half _Brightness;
            CBUFFER_END

            /// In radians that the gas at a metre from the sun turns, before its streaks begin again. Longer, and they would
            /// be wound up so tight that nothing is left of them
            static const float WindUp = 2.4;

            struct Attributes
            {
                /// Its angle around the sun, and how far away
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// Two places in the picture. While the streaks of one are wound up, the other begins again
                float4 places : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float2 PlaceInNoise(float angle, float radius, float windUp)
            {
                return float2((angle - windUp * WindUp * pow(abs(radius), -1.2)) / Round * 3, radius * .42 + windUp * .13);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float angle = input.positionOS.x;
                float radius = input.positionOS.y;
                float3 position = TransformObjectToWorld(OnOrbit(angle, radius, 0));
                output.positionCS = TransformWorldToHClip(position);

                // The wind blows it outwards, so what is here now was closer to the sun before
                float before = radius - _Dust.w * 4.5;
                half thick = smoothstep(.32, .75, before) * smoothstep(4.4, 3.3, radius) * (1 - _Dust.w);
                half fallen = _Dust.x * _Dust.x;
                half wake = 0;
                for (int i = 0; i < 8; i++)
                {
                    float away = (radius - _Rings[i].x) / (.10 + .025 * _Rings[i].x);
                    half swept = SweptBy(i, angle - _Rings[i].w);
                    thick *= 1 - swept * exp(-away * away);
                    // The planet pushes the gas away to both sides
                    float edge = abs(away) - 1.7;
                    wake += swept * exp(-edge * edge * 5) * (1 - _Dust.w);
                }

                half lit = saturate((_Shine.x - radius) / .35);
                half3 light = DustColor(radius) * thick * (.35 + .9 * Arms(angle, radius)) * lit + DustColor(radius) * wake * .35;
                light += DarkDust * thick * .25 * (1 - lit) + FirstLight * Crest(radius) * .9;
                output.light = light * fallen * _Brightness * (1 - .45 * _Dust.z) * NotTooClose(position, .35, 1.3);

                float turned = -_Turned / WindUp;
                output.places = float4(PlaceInNoise(angle, radius, -frac(turned)), PlaceInNoise(angle, radius, -frac(turned + .5)) + .37);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half first = abs(frac(-_Turned / WindUp) * 2 - 1);
                half3 one = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.xy).rgb;
                half3 two = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.zw).rgb;
                half3 noise = lerp(one, two, first);
                half cloud = noise.r * .6 + noise.b * .4;
                cloud = saturate(cloud * 2.6 - .75);
                return half4(input.light * (.18 + cloud * cloud * 1.5), 0);
            }
            ENDHLSL
        }
    }
}
