// Drops of lava that jump up out of the lake, all the time and always somewhere else. Each group of drops waits its turn, jumps, and falls back.
// All drops are one mesh, and everything happens per corner.
Shader "SolAR/Lava Drops"
{
    Properties
    {
        _Middle("Middle Of The Lake In The Mesh (metres)", Vector) = (0, 0, 160, 0)
        _Reach("How Far From The Middle They Come Up (metres)", Float) = 118
        _Speed("Slowest And Fastest (metres per second)", Vector) = (7, 13, 0, 0)
        _Gravity("Gravity", Float) = 8.87
        _Drop("Smallest And Largest (metres)", Vector) = (.16, .55, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "MoltenLake.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Middle;
                float4 _Speed;
                float4 _Drop;
                float _Reach;
                float _Gravity;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// The number of the group, and three chances
                float4 chance : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Chance(float2 seed)
            {
                float3 p = frac(float3(seed.xyx) * .1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float group = input.chance.x;
                float round = _Time.y / (3.4 + 1.7 * Chance(float2(group, 5))) + group * .37;
                float turn = floor(round), time = frac(round) * 4.2 - input.chance.y * .5;

                // The first groups always play at the spring, the others are somewhere else every time
                float away = sqrt(Chance(float2(group + 11, turn))) * _Reach, angle = Chance(float2(turn, group + 3)) * TWO_PI;
                float2 where = group < 1.5 ? Spring + float2(9 * (group * 2 - 1), 4) : float2(sin(angle), cos(angle)) * away;

                float strong = lerp(_Speed.x, _Speed.y, Chance(float2(group + 40, turn)) * (.45 + .55 * input.chance.z)) * (1 + .5 * _LakePower);
                float aside = input.chance.w * TWO_PI * 5;
                float3 speed = float3(sin(aside) * .42, 1, cos(aside) * .42) * strong;
                float3 position = float3(where.x, -.4, where.y) + speed * time - float3(0, .5 * _Gravity * time * time, 0);
                speed.y -= _Gravity * time;

                // A fast drop is long and thin
                float3 heading = normalize(speed);
                float size = lerp(_Drop.x, _Drop.y, input.chance.z * input.chance.z) * step(0, time) * step(-1.5, position.y);
                float3 corner = input.positionOS.xyz * size;
                corner += heading * (dot(corner, heading) * min(length(speed) * .07, .7));

                float3 positionWS = TransformObjectToWorld(_Middle.xyz + position + corner);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.color = ThroughHotAir(HeatColor(1.75h - max(time, 0) * .55h + input.positionOS.y * .2h), distance(positionWS, BetweenTheEyes()));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(input.color, 1);
            }
            ENDHLSL
        }
    }
}
