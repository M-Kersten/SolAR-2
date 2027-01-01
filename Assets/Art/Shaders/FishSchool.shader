// A school of fish in one mesh. Each fish is a metre long in the mesh, and swims by itself here: in a lazy school in front of
// the player, or one after the other around the deck. FishSchoolView only counts how far the first one is.
Shader "SolAR/Fish School"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("One fish, from nose to tail", 2D) = "white" {}
        _Middle("Middle Of The School (metres)", Vector) = (-1.7, 2.6, 6.0, 0)
        _Lane("How Far The School Swims (metres)", Vector) = (1.3, .25, .8, 0)
        _Spread("Size Of The School (metres)", Vector) = (1.9, .62, 1.1, 0)
        _Water("Water", Color) = (.10, .38, .50, 1)
        _Sight("How Far You Can See (metres)", Float) = 15
        _FromAbove("Light From Above", Color) = (1.05, 1.15, 1.10, 1)
        _FromBelow("Light From Below", Color) = (.30, .50, .52, 1)
        _Glow("Pointed At", Range(0, 1)) = 0
        [HideInInspector] _Moved("Time", Float) = 0
        [HideInInspector] _Turn("How far the first fish is around the deck", Float) = 0
        [HideInInspector] _TurnSpeed("Per second", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            // The fins are flat
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "SeaRocks.hlsl"
            #include "SeaLight.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _Middle;
                float4 _Lane;
                float4 _Spread;
                half4 _Water;
                half4 _FromAbove;
                half4 _FromBelow;
                float _Sight;
                float _Moved;
                float _Turn;
                float _TurnSpeed;
                half _Glow;
            CBUFFER_END

            static const float FullRound = 6.2831853;
            /// In radians. How far the last fish is behind the first, the same as in FishSchoolView, and the way to the circle
            static const float QueueLength = 4.4;
            static const float JoinLength = 1.5;
            /// The circle around the deck, in metres. The railing is at 1.56
            static const float2 CircleRadius = float2(2.75, 3.65);
            static const float2 CircleHeight = float2(1.0, 2.5);
            /// To see where a fish is going, in seconds
            static const float Ahead = .12;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                /// Which fish this is, from 0 to 1, and how big it is
                float2 fish : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half3 light : TEXCOORD1;
                half haze : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float4 Chances(float seed)
            {
                return frac(sin(seed * float4(127.1, 311.7, 74.7, 269.5) + 1.7) * 43758.5453);
            }

            /// Where a fish is, from the middle of the deck
            float3 PlaceOf(float fish, float moved, float turn)
            {
                float4 chance = Chances(fish);
                float4 mood = Chances(fish + 3.1) * FullRound;

                float round = moved * .16;
                float3 place = _Middle.xyz + float3(cos(round), sin(round * 2.3), sin(round)) * _Lane.xyz;
                // More fish in the middle than at the edge
                place += (chance.xyz + Chances(fish + 7.7).xyz - 1) * _Spread.xyz;
                place += sin(moved * float3(.45, .62, .53) + mood.xyz) * float3(.22, .10, .20);

                // Around the deck and back. A fish that has not started yet, or is done, is in the school
                float passed = clamp(turn - fish * QueueLength, 0, FullRound);
                float joined = smoothstep(0, JoinLength, passed) * smoothstep(FullRound, FullRound - JoinLength, passed);
                float around = atan2(place.x, place.z);
                float away = lerp(length(place.xz), lerp(CircleRadius.x, CircleRadius.y, chance.w), joined);
                float height = lerp(place.y, lerp(CircleHeight.x, CircleHeight.y, chance.y), joined);
                height = lerp(height, LiftOverRocks(height, around + passed), joined);
                float sine, cosine;
                sincos(around + passed, sine, cosine);
                return float3(sine * away, height, cosine * away);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float fish = input.fish.x;
                float3 place = PlaceOf(fish, _Moved, _Turn);
                float3 heading = PlaceOf(fish, _Moved + Ahead, _Turn + _TurnSpeed * Ahead) - place;
                // They swim up and down with their nose only a little
                heading.y *= .6;
                float3 ahead = normalize(heading + float3(1e-5, 0, 0));
                float3 side = normalize(cross(float3(0, 1, 0), ahead));
                float3 up = cross(ahead, side);

                // The tail moves the most, and further when the fish is in a hurry. Always as often: time times a speed that changes
                // would make it race
                float along = input.positionOS.z;
                float speed = length(heading) / Ahead;
                float beat = _Moved * 8 + fish * 611;
                float3 shape = input.positionOS.xyz;
                shape.x += sin(beat + along * 5) * .10 * saturate(.35 - along) * (.6 + .4 * saturate(speed));
                shape *= lerp(.20, .34, input.fish.y);

                float3 position = place + side * shape.x + up * shape.y + ahead * shape.z;
                float3 normal = side * input.normalOS.x + up * input.normalOS.y + ahead * input.normalOS.z;
                float3 positionWS = TransformObjectToWorld(position);
                float3 normalWS = TransformObjectToWorldNormal(normal);

                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = input.uv;
                // A silver side now and then mirrors the light from above
                half mirror = pow(saturate(1 - abs(normalWS.y - .35)), 6) * .5;
                output.light = lerp(_FromBelow.rgb, _FromAbove.rgb, normalWS.y * .5 + .5) + mirror + _Glow * .8;
                output.light += LampInSea(positionWS) * .9;
                output.haze = 1 - exp(-distance(positionWS, _WorldSpaceCameraPos) / _Sight);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 color = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * input.light;
                return half4(lerp(color, _Water.rgb, input.haze), 1);
            }
            ENDHLSL
        }
    }
}
