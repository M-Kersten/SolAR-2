// The rings of Saturn and Uranus: ice that stops light and throws it back. A corner of the mesh only says how far around it is
// (X, from 0 to 1) and how far from the inside to the outside (Y, from 0 to 1). Here that becomes a flat ring around the equator
Shader "SolAR/Planet Ring"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _RingMap("Rings, From The Planet Outwards (A: how much light they stop)", 2D) = "white" {}
        _Edges("Inside And Outside, In Radii Of The Planet", Vector) = (1, 2.3, 0, 0)
        _Light("Brightness", Range(0, 3)) = 1
        _Flat("How Flat The Planet Is", Range(.8, 1)) = .902
        [HideInInspector] _Shown("Light That Has Arrived", Range(0, 3)) = 1
        [HideInInspector] _Heat("Still Hot From Its Birth", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // Also into alpha: ice hides the real room as much as it hides what is behind it
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Edges;
                half _Light;
                half _Flat;
                half _Shown;
                half _Heat;
            CBUFFER_END

            TEXTURE2D(_RingMap); SAMPLER(sampler_RingMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float angle = input.positionOS.x * TWO_PI;
                output.place = float3(sin(angle), 0, cos(angle)) * lerp(_Edges.x, _Edges.y, input.positionOS.y);
                output.positionWS = TransformObjectToWorld(output.place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half4 ice = SAMPLE_TEXTURE2D(_RingMap, sampler_RingMap, float2((length(input.place.xz) - _Edges.x) / (_Edges.y - _Edges.x), .5));
                float3 toSun = normalize(mul((float3x3)UNITY_MATRIX_I_M, DirectionToSun(TransformObjectToWorld(float3(0, 0, 0)))));

                // The planet throws its shadow on them
                float before = dot(input.place, toSun);
                float beside = length((input.place - toSun * before) * float3(1, 1 / _Flat, 1));
                half lit = before > 0 ? 1 : lerp(.04h, 1, smoothstep(.96, 1.04, beside));

                // On the side that has no sun, only a bit of light comes through
                float3 toEye = mul((float3x3)UNITY_MATRIX_I_M, BetweenTheEyes() - input.positionWS);
                lit *= toEye.y * toSun.y > 0 ? 1 : .35h;
                half3 color = ice.rgb * (lit * _Light * _Shown + .06h);
                return half4(lerp(color, half3(1.1h, .36h, .07h), _Heat * .85h) * ice.a, ice.a) * (1 - _Heat);
            }
            ENDHLSL
        }
    }
}
