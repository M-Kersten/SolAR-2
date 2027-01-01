// Ice that falls from the rings of Saturn: tiny grains in the light of the sun. All grains are one mesh. Where each of them is
// follows from its number and from how far the ice has fallen, which IceRainView sets. So everything can hang still in the air.
// Behind a dish it is dry: on the dish the grains slide to the edge, and there they fall like a curtain. It only adds light.
Shader "SolAR/Ice Rain"
{
    Properties
    {
        [HDR] _Color("Light Of A Grain", Color) = (1.0, 1.05, 1.12, 1)
        _Size("Size Of A Grain (metres)", Float) = .0052
        _Streak("Length Of Its Streak (metres)", Float) = .05
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-10" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Size;
                float _Streak;
                /// Where the ice falls to. W is how far it has fallen, in metres
                float4 _Fall;
                /// Between who stands in it. W is how much ice there is, from 0 to 1
                float4 _Middle;
                /// The middle of the dish. W is how much of it is turned to the ice, 0 when there is none
                float4 _Dish;
                float _DishSize;
            CBUFFER_END

            #define ROUND 6.2831853
            /// Of the column of ice, in metres
            static const float Radius = 2.3;
            static const float Before = 14;
            static const float After = 3.2;
            /// How much the column bends up to the ring, far away
            static const float Bend = .032;
            static const float BendFrom = 3;
            /// Of the dry place behind the dish, for every metre. As in IceRainView
            static const float DryGrowth = .55;
            /// From here on the grains go to the edge of the dish, in metres
            static const float Slide = .32;
            /// Smaller than a pixel a grain would flicker. At a metre from the eyes, in metres
            static const float SmallestSize = .0011;
            /// Nothing comes closer to the eyes than this, in metres
            static const float2 NearEyes = float2(.45, 1.0);

            struct Attributes
            {
                /// The corner of the square
                float4 positionOS : POSITION;
                float number : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float4 Chances(float number)
            {
                return frac(sin(number * float4(127.1, 311.7, 74.7, 269.5) + 1.7) * 43758.5453);
            }

            /// @param along In metres past the middle. Below 0 it still has to come there
            /// @param onDish From 0 to 1: how close it is to the moment when it hits the dish
            float3 PlaceGrain(float2 chance, float along, float3 side, float3 up, out half onDish)
            {
                float angle = chance.x * ROUND;
                float3 place = _Middle.xyz + _Fall.xyz * along + (side * cos(angle) + up * sin(angle)) * Radius * sqrt(chance.y);
                float far = max(-along - BendFrom, 0);
                place.y += Bend * far * far;

                float3 fromDish = place - _Dish.xyz;
                float past = dot(fromDish, _Fall.xyz);
                float3 aside = fromDish - _Fall.xyz * past;
                float away = max(length(aside), .001);
                float edge = _DishSize * _Dish.w * (1 + DryGrowth * max(past, 0));
                // What falls on the dish comes together at its edge, and what falls next to it makes room for that
                float inside = min(away, _DishSize);
                float pushed = edge * edge + away * away - .75 * inside * inside;
                float near = smoothstep(-Slide, .03, past) * _Dish.w;
                onDish = near * (away < _DishSize ? 1 : 0) * saturate(1 - abs(past + .1) / .2);
                return _Dish.xyz + _Fall.xyz * past + aside * (sqrt(lerp(away * away, pushed, near)) / away);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float4 chance = Chances(input.number);
                float4 other = Chances(input.number + 5.3);
                float3 side = normalize(cross(float3(0, 1, 0), _Fall.xyz));
                float3 up = cross(_Fall.xyz, side);
                float whole = Before + After;
                float along = frac(chance.z + _Fall.w * (.8 + .4 * chance.w) / whole) * whole - Before;
                half onDish, unused;
                float3 position = PlaceGrain(chance.xy, along, side, up, onDish);
                float3 last = PlaceGrain(chance.xy, along - _Streak, side, up, unused);

                float3 toEyes = GetCameraPositionWS() - position;
                float distance = length(toEyes);
                toEyes /= distance;
                float3 way = position - last;
                float length_ = max(length(way), .001);
                way /= length_;

                half light = saturate((_Middle.w * 1.12 - other.w) * 9);
                light *= saturate((along + Before) / 4) * saturate((After - along) / 1.2);
                light *= smoothstep(NearEyes.x, NearEyes.y, distance);
                light *= .55 + .45 * sin(other.x * ROUND + along * (4 + 9 * other.y));
                light *= 1 + 1.6 * onDish;

                // A few grains are a lot larger than the rest
                float large = other.z * other.z;
                float size = _Size * (.6 + 1.5 * large * large);
                float smallest = distance * SmallestSize;
                light *= saturate(size / smallest);
                size = max(size, smallest);

                float3 across = cross(way, toEyes);
                across /= max(length(across), .05);
                // The grain is at the front of its streak
                position += across * input.positionOS.x * size + way * (input.positionOS.y * (length_ * .5 + size) - length_ * .5);
                output.positionCS = TransformWorldToHClip(position);
                output.fromMiddle = input.positionOS.xy;
                output.light = _Color.rgb * light;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half across = saturate(1 - input.fromMiddle.x * input.fromMiddle.x);
                half along = input.fromMiddle.y * .5h + .5h;
                half tail = along * along * saturate((1 - along) * 7);
                return half4(input.light * across * across * tail * 1.5h, 0);
            }
            ENDHLSL
        }
    }
}
