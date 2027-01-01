// The sea of clouds at the pole of Uranus. It is painted with light from five sides, one in each channel of the two pictures, and this mixes
// them for where the Sun is now. All lights are the square root of what they are, which leaves more steps for the dark ones.
Shader "SolAR/Long Day Clouds"
{
    Properties
    {
        [NoScaleOffset] _CloudsA("Light from ahead: low (R), high (G). From above (B). Where there are clouds (A)", 2D) = "black" {}
        [NoScaleOffset] _CloudsB("Light from behind: high (R), low (G). From the sky (B). How clear the air is (A)", 2D) = "black" {}
        [NoScaleOffset] _Painting("The stars (360 degrees)", 2D) = "black" {}
        _Brightest("The light that is white in the pictures", Float) = 1.35
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+100" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "LongDay.hlsl"

            TEXTURE2D(_CloudsA);
            SAMPLER(sampler_CloudsA);
            TEXTURE2D(_CloudsB);
            SAMPLER(sampler_CloudsB);
            half _Brightest;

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

            /// The painter gave the clouds near the horizon the most room, and began 12 degrees above it. See pitchOf in paint_long_day.cpp
            float2 PlaceInClouds(float3 direction)
            {
                float2 place = PlaceInPainting(direction);
                float up = (place.y - .5) * 2;
                float down = (sqrt(.1764 + 2.32 * saturate(-up)) - .42) / 1.16;
                return float2(place.x, 1 - (up > 0 ? .125 * (1 - up * 7.5) : .125 + .875 * down));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            half3 CloudLight(half4 a, half4 b)
            {
                half sun = dot(a.rgb * a.rgb, _LongDayAhead) + dot(b.rg * b.rg, _LongDayBehind);
                return (_LongDaySunColor * (sun * 1.02h) + _LongDayAmbient * (b.b * b.b * 2.1h)) * _Brightest;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float3 direction = normalize(input.fromPainter);
                float2 place = PlaceInClouds(direction);
                half4 a = SAMPLE_TEXTURE2D(_CloudsA, sampler_CloudsA, place);
                half4 b = SAMPLE_TEXTURE2D(_CloudsB, sampler_CloudsB, place);

                // What is far away gets the color of the sky just above it
                half3 haze = LongDayAir(normalize(float3(direction.x, .012, direction.z)));
                half3 color = CloudLight(a, b) * b.a + haze * ((1 - b.a) * a.a);
                UNITY_BRANCH
                if (a.a < .995h)
                {
                    half3 behind = LongDaySky(direction, input.positionCS.xy);
                    // A gap in the clouds below the horizon shows more clouds, further away. The painter stopped before those
                    half below = smoothstep(.030h, .010h, half(direction.y));
                    if (below > 0)
                    {
                        half4 farA = SAMPLE_TEXTURE2D_LOD(_CloudsA, sampler_CloudsA, place, 5);
                        half4 farB = SAMPLE_TEXTURE2D_LOD(_CloudsB, sampler_CloudsB, place, 5);
                        half3 clouds = CloudLight(farA, farB) / max(farA.a * farA.a, .1h);
                        behind = lerp(behind, lerp(haze, clouds, .75h), below);
                    }
                    color += behind * (1 - a.a);
                }
                return half4(LikeFilm(color), 1);
            }
            ENDHLSL
        }
    }
}
