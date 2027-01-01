// The sheet of light itself, as far as you can see it in the thin air: bright near the camera, and gone further away. Seen
// from the side it is almost nothing. The closer it comes to the eyes of the player, the brighter it gets, but slowly: it
// is never a flash.
Shader "SolAR/Photo Beam"
{
    Properties
    {
        [HDR] _Color("Light", Color) = (1, .93, .78, 1)
        _Length("Length (metres)", Float) = 6
        [HideInInspector] _Strength("Strength", Float) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Length;
                float _Strength;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Across the sheet from -1 to 1, and along it from 0 to 1
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = input.uv;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half across = saturate(1 - abs(input.uv.x));
                half along = input.uv.y;
                half light = across * across * exp(-along * 3.2h) * smoothstep(1, .55h, along) * smoothstep(0, .03h, along);
                // Right in front of the eyes there is nothing, or it would be a wall of light
                half clear = smoothstep(.35h, 1.3h, distance(input.positionWS, GetCameraPositionWS()));
                return half4(_Color.rgb * (light * clear * _Strength), 0);
            }
            ENDHLSL
        }
    }
}
