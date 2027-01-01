// The fire around the model sun: one ring, from its edge outwards. A corner of the mesh only says how far around it is (X, from
// 0 to 1) and how far from the inside to the outside (Y, from 0 to 1). The ring stands around what each eye sees of the ball,
// so it fits from every side, and there are no flat flames in layers over each other. It hangs back when the sun moves.
Shader "SolAR/Sun Fire"
{
    Properties
    {
        [NoScaleOffset] _NoiseMap("Soft Noise (RG)", 2D) = "grey" {}
        _Edges("Inside And Outside, In Radii Of The Sun", Vector) = (.985, 1.75, 0, 0)
        _Fire("Fire", Color) = (1, .57, .16, 1)
        _Glow("Glow", Color) = (1, .64, .27, 1)
        _Cover("How Much Of The Room The Flames Hide", Range(0, 1)) = .55
        _Tall("How Tall The Flames Are, In Radii", Range(0, .6)) = .24
        [HideInInspector] _Shown("How Bright", Range(0, 3)) = 1
        [HideInInspector] _Drag("How Far It Hangs Back, In Metres", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // Light alone would be pink in front of a white wall. So the flames hide a part of it, and the glow around them nothing
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Edges;
                float4 _Drag;
                half4 _Fire;
                half4 _Glow;
                half _Tall;
                half _Cover;
                half _Shown;
            CBUFFER_END

            TEXTURE2D(_NoiseMap); SAMPLER(sampler_NoiseMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// How far around, and how far from the edge of the sun in radii
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 middle = TransformObjectToWorld(float3(0, 0, 0));
                float radius = length(mul((float3x3)UNITY_MATRIX_M, float3(1, 0, 0)));
                float3 toEye = GetCameraPositionWS() - middle;
                float away = max(length(toEye), radius * 1.05);
                float3 view = toEye / away;
                // The edge that an eye sees of a ball is a circle in front of its middle, a bit smaller than the ball
                float part = radius / away;
                float3 center = middle + view * (radius * part);
                float edge = radius * sqrt(1 - part * part);
                float3 right = normalize(cross(view, float3(0, 1, 0)) + float3(1e-5, 0, 0));
                float3 up = cross(right, view);
                float angle = input.positionOS.x * TWO_PI;
                // More corners close to the edge, where the flames are
                float outwards = input.positionOS.y * input.positionOS.y;
                float ring = lerp(_Edges.x, _Edges.y, outwards);
                float3 positionWS = center + (right * cos(angle) + up * sin(angle)) * (edge * ring) + _Drag.xyz * outwards;
                output.positionCS = TransformWorldToHClip(positionWS);
                output.place = float2(input.positionOS.x, ring - 1);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float around = input.place.x, away = input.place.y, time = _Time.y;
                // The picture repeats, so it fits together after a whole number of times around. The flames go outwards
                half wide = SAMPLE_TEXTURE2D(_NoiseMap, sampler_NoiseMap, float2(around * 2 + frac(.011 * time), away * .3 - frac(.035 * time))).r;
                half small = SAMPLE_TEXTURE2D(_NoiseMap, sampler_NoiseMap, float2(around * 7 + wide * .16 - frac(.017 * time), away * .9 - frac(.10 * time))).g;
                half high = .05h + _Tall * saturate((wide - .25h) * 1.6h) * (.35h + .65h * small);
                half outward = max(away, 0);
                half inside = outward / high;
                half fade = smoothstep(_Edges.y - 1, .25h, outward);
                half fire = exp(-inside * sqrt(inside)) * (.55h + .75h * small);
                half glow = .40h * exp(-7.5h * outward) + .10h * exp(-2.4h * outward);
                fire *= fade;
                return half4((_Fire.rgb * fire + _Glow.rgb * (glow * fade)) * _Shown, saturate(fire * _Shown) * _Cover);
            }
            ENDHLSL
        }
    }
}
