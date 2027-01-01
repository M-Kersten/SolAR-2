// Rings in a pool, from the drops that fall in it. One mesh for all pools: every square finds a new place in its pool for the next drop. A ring is a small wave, so one
// side of it mirrors a brighter part of the sky than the other side.
Shader "SolAR/Rain Rings"
{
    Properties
    {
        _Strength("Strength", Range(0, 1)) = .30
        _Life("How long a ring lasts (seconds)", Float) = 2.1
        _Radius("How wide it gets (metres)", Float) = .34
        _Fall("When the first drops arrive (seconds)", Float) = 5
        _Sun("Way To The Sun", Vector) = (.47, .64, .60, 0)
        [HideInInspector] _Clock("Seconds since it began", Float) = 0
        [HideInInspector] _End("When the last drops start", Float) = 1000000
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-80" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // Half grey changes nothing, darker makes it darker and lighter makes it lighter
            Blend DstColor SrcColor
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Sun;
                half _Strength;
                float _Life;
                float _Radius;
                float _Fall;
                float _Clock;
                float _End;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;    // The middle of its pool
                float3 drop : TEXCOORD0;         // The corner of the square, from -1 to 1, and its own number from 0 to 1
                float4 pool : TEXCOORD1;         // Half as long and half as wide as the pool, and the way it lies
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 spot : TEXCOORD0;         // The place in the square, and how strong it still is
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float number = input.drop.z;
                float life = _Life * (.8 + .4 * frac(number * 5.7));
                float turn = _Clock / life + number;
                float age = frac(turn);
                float began = (floor(turn) - number) * life - _Fall;
                float isThere = step(0, began) * step(began, _End);
                float2 random = frac(sin(float2(floor(turn) * 12.99 + number * 78.23, floor(turn) * 39.35 + number * 11.14)) * 4375.85);
                float2 place = sqrt(random.x) * .86 * float2(cos(random.y * 6.283), sin(random.y * 6.283)) * input.pool.xy;
                float2 way = input.pool.zw;
                float size = _Radius * (.10 + .90 * sqrt(age)) * isThere;
                float3 middle = input.positionOS.xyz + float3(way.x * place.x - way.y * place.y, 0, way.y * place.x + way.x * place.y);
                float3 position = TransformObjectToWorld(middle + float3(input.drop.x, 0, input.drop.y) * size);
                // The shape of the ground is coarse. A bit closer to the eyes it stays in front of that, and it looks the same
                float3 eyes = BetweenTheEyes();
                position = eyes + (position - eyes) * .965;
                output.positionCS = TransformWorldToHClip(position);
                output.spot = float3(input.drop.xy, (1 - age) * sqrt(1 - age));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 spot = input.spot.xy;
                float away = length(spot);
                half wave = sin((away - .72) * 21) * smoothstep(.30, .72, away) * smoothstep(1, .86, away);
                half side = dot(spot / max(away, .001), normalize(_Sun.xz));
                return half4((.5h + _Strength * input.spot.z * wave * (.55h + .45h * side)).xxx, 1);
            }
            ENDHLSL
        }
    }
}
