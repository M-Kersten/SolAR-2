// The strings of the harp: thin lines of light over the painted rings of Saturn. A string that the player strikes trembles, and from then on a spot of
// light runs along it, just as fast as the ice goes round there. The object is as large as the planet: 1 is its radius, and Y is its north pole.
Shader "SolAR/Ring Harp"
{
    Properties
    {
        [HDR] _Inner("Colour of the fastest string", Color) = (.80, .95, 1.25, 1)
        [HDR] _Outer("Colour of the slowest string", Color) = (1.35, .92, .45, 1)
        _Strength("Brightness", Float) = 1
        _Flat("How flat the planet is", Float) = .902
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            // Next to a string the ring gets darker, because light doesn't show on bright ice
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            #define STRINGS 8

            /// For every string: how much it trembles (X), how bright its spot is (Y), where that is, in turns (Z). Set by RingHarpView
            float4 _Strings[STRINGS];
            /// The eyes of the player, in this object
            float4 _Eyes;

            CBUFFER_START(UnityPerMaterial)
                half4 _Inner;
                half4 _Outer;
                half _Strength;
                float _Flat;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Across the string from -1 to 1, along it in turns, its number, and how far it is from the middle of the planet
                float4 place : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0;
                float3 positionOS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.positionOS = input.positionOS.xyz;
                output.place = input.place;
                return output;
            }

            /// The planet is only painted, so here it has to hide what is behind it. The same for both eyes: at this distance they see the same
            half IsInFront(float3 place)
            {
                float3 toPlace = place - _Eyes.xyz;
                float3 from = _Eyes.xyz;
                from.y /= _Flat;
                toPlace.y /= _Flat;
                float a = dot(toPlace, toPlace);
                float b = dot(from, toPlace);
                float under = b * b - a * (dot(from, from) - 1);
                // 1 is the place itself, less is nearer
                float hit = (-b - sqrt(max(under, 0))) / a;
                return under > 0 && hit < 1 ? 0 : 1;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float4 mine = _Strings[(int)round(input.place.z)];
                float turn = input.place.y;
                float number = input.place.z;
                float tremble = mine.x * .42 * sin(turn * 6.2832 * (9 + number)) * sin(_Time.y * (27 + 2 * number));
                float across = input.place.x - tremble;
                half fine = exp(-across * across * 190);
                half soft = exp(-across * across * 8);
                // The light runs ahead of its tail
                float behind = frac(mine.z - turn) * 6.2832 * input.place.w;
                float ahead = min(behind, frac(turn - mine.z) * 6.2832 * input.place.w);
                half tail = exp(-behind * 1.35);
                // As round as a drop: a strip is .062 to each side
                half2 drop = half2(input.place.x * .062, ahead);
                half head = exp(-dot(drop, drop) * 1300) * 2.2 + exp(-dot(drop, drop) * 330) * .55;
                half seen = saturate((1 - abs(input.place.x)) * 5) * IsInFront(input.positionOS);
                half3 light = lerp(_Inner.rgb, _Outer.rgb, number / (STRINGS - 1)) * (fine * (mine.x * .95 + mine.y * (.12 + .95 * tail)) + soft * (mine.x * .10 + mine.y * .16 * tail));
                light += lerp(_Inner.rgb, half3(1, .96, .88), .6) * (head * mine.y);
                half dark = soft * .62 * saturate(mine.x + mine.y * (.25 + .75 * tail));
                return half4(light * seen * _Strength, dark * seen);
            }
            ENDHLSL
        }
    }
}
