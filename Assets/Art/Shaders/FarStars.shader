// The stars far behind the solar system in the room. Each of them is a small square on a ball around the player. They are
// endlessly far away: they don't come closer when the player walks, and everything in the room is in front of them. There is
// no air in space, so they don't twinkle. How well they show is in RoomLight.hlsl.
Shader "SolAR/Far Stars"
{
    Properties
    {
        _Brightness("Brightness", Range(0, 8)) = 3.6
        _Cool("Blue Star", Color) = (.72, .84, 1, 1)
        _Warm("Orange Star", Color) = (1, .80, .58, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RoomLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Cool;
                half4 _Warm;
                half _Brightness;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 square : TEXCOORD0;
                /// Its brightness, how warm the color is, and when it comes out: 0 is first, 1 is last
                float3 light : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half2 square : TEXCOORD0;
                half3 color : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = normalize(input.positionOS.xyz);
                float3 direction = float3(place.x * _FarSky.z + place.z * _FarSky.y, place.y, place.z * _FarSky.z - place.x * _FarSky.y);
                output.positionCS = TransformWorldToHClip(GetCameraPositionWS() + direction * 50);
                // As far away as the sky
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                output.square = input.square * 2 - 1;

                half isOut = smoothstep(0, .22, _FarSky.x * 1.22 - input.light.z);
                output.color = lerp(_Cool.rgb, _Warm.rgb, input.light.y) * (input.light.x * _Brightness * isOut * FarLight(direction));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half away = saturate(length(input.square));
                half light = exp(-away * away * 11) + .12h * (1 - away) * (1 - away);
                return half4(input.color * light, 0);
            }
            ENDHLSL
        }
    }
}
