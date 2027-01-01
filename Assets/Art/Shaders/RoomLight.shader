// The player's own room as a skybox: its light, and faint gas between the stars far behind it. See RoomLight.hlsl
Shader "SolAR/Room Light"
{
    Properties
    {
        [NoScaleOffset] _Gas("Gas Far Away", Cube) = "black" {}
        _GasLight("Brightness Of The Gas", Range(0, 1)) = .3
        _GasShade("How Much Of The Room It Hides", Range(0, 1)) = .3
    }

    SubShader
    {
        Tags { "RenderType" = "Background" "Queue" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RoomLight.hlsl"

            TEXTURECUBE(_Gas);
            SAMPLER(sampler_Gas);

            CBUFFER_START(UnityPerMaterial)
                half _GasLight;
                half _GasShade;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 direction : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.direction = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 room = RoomLight(input.direction, input.positionCS.xy);
                float3 direction = normalize(input.direction);
                float3 turned = float3(direction.x * _FarSky.z - direction.z * _FarSky.y, direction.y, direction.x * _FarSky.y + direction.z * _FarSky.z);
                half3 gas = SAMPLE_TEXTURECUBE(_Gas, sampler_Gas, turned).rgb * FarLight(direction) * smoothstep(.35, 1, _FarSky.x);
                // In front of a white wall light alone hardly shows, so thick gas hides a bit of that wall too
                room.a = 1 - (1 - room.a) * (1 - _GasShade * max(gas.r, max(gas.g, gas.b)));
                // It is so faint that each step in brightness would be a line
                half noise = (InterleavedGradientNoise(input.positionCS.xy, 0) - .5h) / 255;
                room.rgb += max(0, gas * _GasLight + noise * step(.001h, gas.r + gas.g + gas.b));
                return room;
            }
            ENDHLSL
        }
    }
}
