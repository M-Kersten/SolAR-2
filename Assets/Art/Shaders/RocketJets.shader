// The fire that shoots out of the engines of a rocket. Every engine has a tongue of its own, and further down they become one. Each of them is a
// ribbon that turns around its own length to face the player. What is in it streams along it.
Shader "SolAR/Rocket Jets"
{
    Properties
    {
        [NoScaleOffset] _Fire("Fire (R tongues, G threads)", 2D) = "grey" {}
        _White("Hottest", Vector) = (1, .93, .72, 0)
        _Yellow("Between", Vector) = (1, .60, .17, 0)
        _Red("Coolest", Vector) = (.62, .13, .02, 0)
        _Stream("Speed, in metres for every second", Float) = 26
        _Cover("How much it hides what is behind it", Range(0, 1)) = .85
        [HideInInspector] _Shape("Width, length in metres, power, the rockets at the sides", Vector) = (1, 40, 1, 1)
    }

    SubShader
    {
        // Before the smoke, because that hangs in front of it
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-1" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RocketLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Shape;
                half4 _White;
                half4 _Yellow;
                half4 _Red;
                float _Stream;
                half _Cover;
            CBUFFER_END

            TEXTURE2D(_Fire);
            SAMPLER(sampler_Fire);

            /// In metres: how much of the fire the picture covers along its length. If the fire streams through more than .6 of it in a
            /// second, light and dark parts pass so fast after each other that it flashes. That can make people ill
            static const float PictureSize = 46;

            struct Attributes
            {
                float4 positionOS : POSITION;    // Where it comes out
                float2 place : TEXCOORD0;        // Across from -1 to 1, along from 0 to 1
                float4 tongue : TEXCOORD1;       // Half its width at the start and at its widest in metres, its part of the length, its own number
                float4 more : TEXCOORD2;         // It belongs to a rocket at the side, how far it rises in metres, how strong, how much it goes to the middle
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0;        // Across, along, how many metres it is along, its own number
                half2 power : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float along = input.place.y;
                float reach = _Shape.y * input.tongue.z;
                float3 start = TransformObjectToWorld(input.positionOS.xyz * float3(1 - input.more.w * along, 1, 1 - input.more.w * along));
                float3 down = TransformObjectToWorldDir(float3(0, -1, 0), false);
                float size = length(down);
                // Hot air goes up, so a tongue that lies on the ground bends up at its end
                float3 position = start + down * (reach * along) + float3(0, size * input.more.y * along * along, 0);
                float3 way = normalize(down * reach + float3(0, size * 2 * input.more.y * along, 0));
                float3 side = normalize(cross(way, LaunchPlayerPosition() - position) + float3(1e-4, 0, 0));
                float wide = lerp(input.tongue.x, input.tongue.y, smoothstep(0, .55, along)) * _Shape.x;
                position += side * (input.place.x * wide * size);

                output.positionCS = TransformWorldToHClip(position);
                output.place = float4(input.place.x, along, along * reach, input.tongue.w);
                output.power = half2(_Shape.z * input.more.z * (input.more.x > .5 ? _Shape.w : 1), reach);
                // Without any fire there is nothing to draw
                if (output.power.x < .004h)
                    output.positionCS = float4(0, 0, -2, 1);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half along = half(input.place.y);
                float metres = input.place.z / PictureSize;
                float time = _Time.y * _Stream / PictureSize;
                float2 stream = float2(input.place.x * .21 + input.place.w, metres - time);
                half large = SAMPLE_TEXTURE2D(_Fire, sampler_Fire, stream).r;
                // The small ones are pushed aside by the large ones, and a bit slower
                float2 smaller = float2(stream.x * 1.7 + large * .10 + .37, (metres - time * .82) * 1.5 + large * .16);
                half2 fine = SAMPLE_TEXTURE2D(_Fire, sampler_Fire, smaller).rg;
                half fire = large * .55h + fine.r * .45h;

                // Straight and smooth where it leaves the engine, and torn to pieces at its end
                half torn = lerp(.10h, 1.05h, saturate(along * 1.25h));
                half across = abs(half(input.place.x)) * lerp(1.22h, 1.02h, along) + (.52h - fire) * torn;
                half body = smoothstep(1, .42h, across);
                half ends = smoothstep(1, .45h, along + (.5h - fire) * .75h) * smoothstep(0, .02h, along);
                // However the fire falls, there is nothing left of it at the edges of the ribbon
                half edges = smoothstep(1, .80h, along) * smoothstep(1, .84h, abs(half(input.place.x)));
                half shape = body * ends * edges;

                half heat = smoothstep(.95h, -.05h, across) * (1.22h - .72h * along) + (fire - .5h) * (.35h + .7h * along) + fine.g * .14h * (1 - along);
                heat -= .45h * smoothstep(.5h, 1, along);
                heat = saturate(heat * (.55h + .45h * input.power.x));
                half3 color = lerp(_Red.rgb, _Yellow.rgb, saturate(heat * 2.4h));
                color = lerp(color, _White.rgb, saturate(heat * 2.3h - 1.05h));
                half power = shape * saturate(input.power.x * 1.4h);
                return half4(color * power, power * _Cover);
            }
            ENDHLSL
        }
    }
}
