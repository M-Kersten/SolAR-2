// A new crater in ground that is painted. It is only a flat sheet, but every pixel follows the line from the eye into the bowl, so the player looks into it.
// The ground that came out is lighter than the old ground, and lies around it in rays. One is the distance from the middle to the edge.
Shader "SolAR/White Crater"
{
    Properties
    {
        _Fresh("New Ground, In The Sun", Color) = (.6, .58, .54, 1)
        _Shade("Light In A Shadow", Color) = (.05, .05, .055, 1)
        _Strength("Strength", Range(0, 1)) = 1
        _Shape("Which One", Range(0, 1)) = 0
        _Blanket("How Far All Of The Ground Is New", Range(1.2, 5)) = 2.3
        // For a crater far away, that leans to the player. The sun would only just touch it, and leave the new ground dark
        _LowestSun("The Sun Is At Least This High", Range(0, 1)) = 0
        // The shape under a painting is not exact, far away less than close by
        _Nearer("Wins From Ground That Is This Part Closer", Range(0, .8)) = .2
        [NoScaleOffset] _Sunny("Where The Sun Shines In The Painting", 2D) = "white" {}
        // From this crater to the eyes of the painter. A crater that doesn't know that lies in the sun
        [HideInInspector] _ToPainterX("", Vector) = (0, 0, 0, 0)
        [HideInInspector] _ToPainterY("", Vector) = (0, 0, 0, 0)
        [HideInInspector] _ToPainterZ("", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-80" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Fresh;
                half4 _Shade;
                half _Strength;
                float _Shape;
                float _Blanket;
                float _LowestSun;
                float _Nearer;
                float4 _ToPainterX;
                float4 _ToPainterY;
                float4 _ToPainterZ;
            CBUFFER_END

            TEXTURE2D(_Sunny);
            SAMPLER(sampler_Sunny);

            /// What that picture shows, in degrees from the eyes of the painter: to both sides, and up. ready_places.py has the same numbers
            static const float2 SunnyFrom = float2(-62, -26);
            static const float2 SunnySize = float2(124, 22);

            /// How high the edge stands above the ground, and how deep the middle is below it
            static const float EdgeHeight = .11;
            static const float BowlDepth = .27;
            /// How far the light ground goes, and with it the sheet
            static const float Furthest = 5;
            /// Further out the ground is nearly flat, and nobody has to look for it
            static const float Bowl = 2.1;
            /// In a painted shadow. Not black, because the player wants to see what they made
            static const half LightInDark = .14h;
            static const int StepsIn = 14;
            static const int StepsToSun = 7;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 eye : TEXCOORD1;
                float3 painted : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(positionWS);
                float4 closer = TransformWorldToHClip(lerp(positionWS, GetCameraPositionWS(), _Nearer));
                output.positionCS.z = closer.z / closer.w * output.positionCS.w;
                output.place = input.positionOS.xyz;
                output.eye = TransformWorldToObject(GetCameraPositionWS());
                float4 onCrater = float4(input.positionOS.xyz, 1);
                output.painted = float3(dot(_ToPainterX, onCrater), dot(_ToPainterY, onCrater), dot(_ToPainterZ, onCrater));
                return output;
            }

            /// A crater is never quite round. This runs often for every pixel, so it has to do without the angle
            float FromMiddle(float2 place)
            {
                float far = length(place);
                float2 way = place / max(far, 1e-3);
                return far * (1 + .05 * sin(dot(way, float2(3.1, 2.3)) + _Shape * 40) + .028 * sin(dot(way, float2(-5.2, 6.7)) + _Shape * 90));
            }

            float HeightAt(float2 place)
            {
                float far = FromMiddle(place);
                float bowl = EdgeHeight - (EdgeHeight + BowlDepth) * (1 - pow(max(far, 1e-3), 2.3));
                float slope = EdgeHeight * pow(max(far, 1e-3), -3.2);
                return far < 1 ? bowl : slope;
            }

            /// Where the line from the eye comes to the ground. From just above the edge until it is under the bowl
            float3 Follow(float3 place, float3 way)
            {
                float down = max(-way.y, .06);
                place -= way * (EdgeHeight / down);
                float3 step = way * ((EdgeHeight + BowlDepth) / down / StepsIn);
                float above = place.y - HeightAt(place.xz);
                for (int i = 0; i < StepsIn; i++)
                {
                    float3 next = place + step;
                    float left = next.y - HeightAt(next.xz);
                    if (left <= 0)
                        return place + step * (above / max(above - left, 1e-4));

                    place = next;
                    above = left;
                }

                return place;
            }

            /// Flat ground has 1
            half LightAt(float3 place, float3 toSun)
            {
                const float reach = .04;
                float height = HeightAt(place.xz);
                float3 normal = normalize(float3(height - HeightAt(place.xz + float2(reach, 0)), reach, height - HeightAt(place.xz + float2(0, reach))));
                float hidden = 0;
                for (int i = 1; i <= StepsToSun; i++)
                {
                    float3 on = place + toSun * (.24 * i);
                    hidden = max(hidden, (HeightAt(on.xz) - on.y) / (.02 * i + .02));
                }

                return min(saturate(dot(normal, toSun)) / max(toSun.y, .1), 2.2) * (1 - saturate(hidden));
            }

            /// The shadows on the plain are only paint
            half SunOn(float3 painted)
            {
                float far = length(painted);
                float2 seen = degrees(float2(atan2(painted.x, painted.z + 1e-5), asin(painted.y / max(far, 1e-3))));
                half sunny = SAMPLE_TEXTURE2D(_Sunny, sampler_Sunny, (seen - SunnyFrom) / SunnySize).r;
                return far < .01 ? 1 : sunny;
            }

            /// The new ground: all of it close to the crater, and further away only in rays. Nobody sees rays in the dark
            half4 NewGround(float2 place, half lit, half sunny)
            {
                float far = FromMiddle(place);
                float around = atan2(place.y, place.x);
                float rays = .5 + .32 * sin(around * 7 + _Shape * 30 + 1.4 * sin(around * 3 + _Shape * 17)) + .24 * sin(around * 17 + _Shape * 71);
                float blanket = smoothstep(_Blanket, 1.1, far);
                float ray = saturate(rays) * smoothstep(Furthest, 1.2, length(place)) * .62;
                half strength = half(saturate(max(blanket, ray * sunny))) * _Strength;
                return half4(_Fresh.rgb * (lerp(_Shade.rgb, 1, lit) * lerp(LightInDark, 1, sunny) * strength), strength);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 toSun = TransformWorldToObjectDir(_MainLightPosition.xyz);
                toSun = normalize(float3(toSun.x, max(toSun.y, _LowestSun), toSun.z));
                float2 onSheet = input.place.xz;
                float3 quarter = (ddx(input.place) + ddy(input.place)) * .25;
                half sunny = SunOn(input.painted);
                half4 seen;
                UNITY_BRANCH
                if (dot(onSheet, onSheet) < Bowl * Bowl)
                {
                    // Two lines for every pixel. The edge of the bowl is not the edge of a triangle, so nothing else makes it smooth
                    float3 one = Follow(input.place - quarter, normalize(input.place - quarter - input.eye));
                    float3 other = Follow(input.place + quarter, normalize(input.place + quarter - input.eye));
                    seen = (NewGround(one.xz, LightAt(one, toSun), sunny) + NewGround(other.xz, LightAt(other, toSun), sunny)) * .5h;
                }
                else
                {
                    // The last bit of the slope outside the edge
                    float steep = EdgeHeight * 3.2 * pow(length(onSheet), -4.2);
                    seen = NewGround(onSheet, half(saturate(toSun.y + steep * dot(normalize(onSheet), toSun.xz)) / max(toSun.y, .1)), sunny);
                }

                return seen;
            }
            ENDHLSL
        }
    }
}
