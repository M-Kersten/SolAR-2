// Fish that swim by themselves around the deck: a few large ones that come by slowly, a troop that grazes the seagrass, or a cloud of small
// ones that hangs above a rock. Each fish is a metre long in the mesh. All of them are one mesh, and the way of each is calculated per corner.
Shader "SolAR/Wandering Fish"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("One fish, from nose to tail", 2D) = "white" {}
        _Radius("How Far From The Deck: Nearest, Farthest (metres)", Vector) = (3, 4.5, 0, 0)
        _Height("How High Above The Deck: Lowest, Highest (metres)", Vector) = (.4, 1.8, 0, 0)
        _Pace("How Fast (metres per second)", Float) = .35
        _Start("Where The First One Is (radians, 0 is ahead)", Float) = 0
        _Troop("From The First To The Last (radians)", Float) = 6.28
        _Rows("Rows Beside Each Other In A Troop", Range(1, 4)) = 1
        _Many("Fish In A Troop With Rows", Float) = 18
        [Header(A cloud of fish that stays)]
        [Toggle] _Stays("Stays Above One Place", Float) = 0
        _Middle("Middle (metres)", Vector) = (3, 2.6, 2, 0)
        _Spread("Size (metres)", Vector) = (1, .5, 1, 0)
        [Header(Light)]
        _Water("Water", Color) = (.10, .38, .50, 1)
        _Sight("How Far You Can See (metres)", Float) = 15
        _FromAbove("Light From Above", Color) = (1.05, 1.15, 1.10, 1)
        _FromBelow("Light From Below", Color) = (.30, .50, .52, 1)
        _Silver("How Much A Side Mirrors", Range(0, 1)) = .5
        _Waves("How Much Its Body Bends", Range(0, .2)) = .07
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
                float4 _Radius;
                float4 _Height;
                float4 _Middle;
                float4 _Spread;
                half4 _Water;
                half4 _FromAbove;
                half4 _FromBelow;
                float _Pace;
                float _Start;
                float _Troop;
                float _Stays;
                float _Rows;
                float _Many;
                float _Sight;
                half _Silver;
                half _Waves;
            CBUFFER_END

            /// To see where a fish is going, in seconds
            static const float Ahead = .25;

            struct Attributes
            {
                /// Metres, for a fish of one metre
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                /// Which fish this is, from 0 to 1, and how long it is in metres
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

            /// Where a fish is, from the middle of the floor of the deck
            float3 PlaceOf(float fish, float time)
            {
                float4 chance = Chances(fish);
                float4 mood = Chances(fish + 3.1) * TWO_PI;
                if (_Stays > .5)
                {
                    float3 place = _Middle.xyz + (chance.xyz + Chances(fish + 7.7).xyz - 1) * _Spread.xyz;
                    return place + sin(time * float3(.31, .43, .37) * (.7 + chance.w * .6) + mood.xyz) * float3(.24, .09, .24)
                        + float3(sin(time * .13), 0, cos(time * .11)) * .25;
                }

                if (_Rows > 1.5)
                {
                    // Every row has its own distance and height, and goes to and fro as one. So no fish swims through another
                    float row = fmod(floor(fish * _Many), _Rows);
                    chance.xy = (row + .5 + (chance.xy - .5) * .3) / _Rows;
                    mood = Chances(row + 3.1) * TWO_PI;
                }

                float radius = lerp(_Radius.x, _Radius.y, chance.x) + sin(time * .11 + mood.x) * .3;
                float around = _Start - fish * _Troop + time * _Pace / _Radius.y + sin(time * .07 + mood.y) * .1;
                float height = lerp(_Height.x, _Height.y, chance.y) + sin(time * .19 + mood.z) * .16;
                float sine, cosine;
                sincos(around, sine, cosine);
                // Over a rock all rows go up together. Else they would all be just above it, in one line
                float lifted = _Rows > 1.5 ? LiftOverRocks(_Height.x, around) + height - _Height.x : LiftOverRocks(height, around);
                return float3(sine * radius, lifted, cosine * radius);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float fish = input.fish.x, size = input.fish.y;
                float3 place = PlaceOf(fish, _Time.y);
                float3 heading = PlaceOf(fish, _Time.y + Ahead) - place;
                // They swim up and down with their nose only a little
                heading.y *= .6;
                float3 ahead = normalize(heading + float3(1e-4, 0, 0));
                float3 side = normalize(cross(float3(0, 1, 0), ahead));
                float3 up = cross(ahead, side);

                // The tail moves the most. A large fish swims with slow strokes
                float3 shape = input.positionOS.xyz;
                float beat = _Time.y * (1.6 + .9 / (size + .12)) + fish * 611;
                shape.x += sin(beat + shape.z * 4.5) * _Waves * saturate(.45 - shape.z);
                shape *= size;

                float3 positionWS = TransformObjectToWorld(place + side * shape.x + up * shape.y + ahead * shape.z);
                float3 normalWS = TransformObjectToWorldNormal(side * input.normalOS.x + up * input.normalOS.y + ahead * input.normalOS.z);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = input.uv;
                half mirror = pow(saturate(1 - abs(normalWS.y - .35)), 6) * _Silver;
                output.light = lerp(_FromBelow.rgb, _FromAbove.rgb, normalWS.y * .5 + .5) + mirror;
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
