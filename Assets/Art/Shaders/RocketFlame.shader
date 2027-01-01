// The glow around the fire of a rocket: a soft spot of light that never gets smaller than a star. It only gives light. The fire itself is in
// RocketJets.shader, and what it does to the air around it is in PaintedSky.hlsl.
Shader "SolAR/Rocket Flame"
{
    Properties
    {
        [HDR] _Hot("Hottest", Color) = (1.5, 1.25, .92, 1)
        [HDR] _Cool("Coolest", Color) = (1.5, .50, .10, 1)
        _Behind("The glow is behind the rocket, in metres", Float) = 9
        _SmallestAngle("Smallest Glow, In Degrees", Float) = .55
        [HideInInspector] _Shape("Half Width, -, Power, -", Vector) = (3, 20, 1, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+2" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "RocketLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Shape;
                half4 _Hot;
                half4 _Cool;
                float _SmallestAngle;
                float _Behind;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 start = TransformObjectToWorld(float3(0, 0, 0));
                float size = length(TransformObjectToWorldDir(float3(0, -1, 0), false));
                float3 toPlayer = LaunchPlayerPosition() - start;
                float away = length(toPlayer);
                toPlayer /= away;

                float2 corner = input.uv * 2 - 1;
                float radius = max(_Shape.x * size, away * tan(radians(_SmallestAngle)));
                float3 side = normalize(cross(float3(0, 1, 0), -toPlayer) + float3(1e-4, 0, 0));
                float3 position = start + (side * corner.x + cross(-toPlayer, side) * corner.y) * radius;
                output.place = corner;
                output.positionCS = TransformWorldToHClip(position);
                // Otherwise it would shine through the rocket. Far away it is a star, and then nothing may be in front of it
                float behind = _Behind * size * saturate(1.5 - away / 200);
                float4 back = TransformWorldToHClip(position - toPlayer * behind);
                output.positionCS.z = back.z / back.w * output.positionCS.w;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half away = dot(half2(input.place), half2(input.place));
                // It ends as softly as it can: with a round edge you see a disc instead of light
                half edge = saturate(1 - away);
                edge *= edge;
                half3 light = _Cool.rgb * (exp(-away * 5) * .10h) + _Hot.rgb * exp(-away * 90);
                return half4(light * (edge * _Shape.z), 0);
            }
            ENDHLSL
        }
    }
}
