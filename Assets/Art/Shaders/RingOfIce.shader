// The widest ring of Saturn, seen from inside it: a soft band of light across the sky. It is made of ice from the fountains, so it starts to shine there and that goes
// on to both sides. In it glitter the grains that just arrived. The band lies on the inside of a very large ring around the player.
Shader "SolAR/Ring Of Ice"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        [HDR] _Color("In the sunlight", Color) = (.62, .74, .95, 1)
        _Sun("Way To The Sun", Vector) = (.69, .24, .69, 0)
        _Shown("How far the light got, from 0 to 1", Range(0, 1)) = 0
        _Strength("Brightness", Range(0, 4)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-95" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float4 _Sun;
                float _Shown;
                half _Strength;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 place : TEXCOORD0;        // Along the ring from the fountains, in turns from -.5 to .5, across from -1 to 1, and how much there is close to the ground
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                half light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(position);
                output.place = input.place.xy;
                float toSun = saturate(dot(normalize(position - GetCameraPositionWS()), normalize(_Sun.xyz)));
                output.light = half((.55 + 1.1 * pow(toSun, 7)) * input.place.z);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float along = input.place.x, across = input.place.y;
                // It grows to both sides, with a soft and a bit crooked front
                float reach = _Shown * .62;
                half2 cloud = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(along * 5 - _Time.y * .004, across * .11 + .3)).bg;
                half there = half(smoothstep(reach, reach - .10, abs(along) + .04 * (cloud.x - .5)));
                half band = half(.70 * exp(-across * across * 26) + .42 * exp(-abs(across) * 4.2)) * saturate(1.0h - abs(half(across))) * 1.25h;
                half threads = .62h + .76h * SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(along * 1.6 + _Time.y * .0022, across * .52)).b;
                // Grains that shine for a moment
                float2 cell = float2(along * 1500 - _Time.y * .35, across * 30);
                float2 id = floor(cell), at = frac(cell) - .5;
                float chance = frac(sin(dot(id, float2(12.9898, 78.233))) * 43758.5453);
                float when = pow(saturate(sin(_Time.y * (.7 + 1.6 * chance) + chance * 90)), 8);
                half glint = half(step(.90, chance) * when * smoothstep(.34, 0, length(at * float2(1, 1.15)))) * band * 2.6h;
                half front = half(exp(-pow((abs(along) - reach + .05) / .035, 2))) * step(.001, _Shown) * step(_Shown, .999);
                return half4(_Color.rgb * (_Strength * input.light * there * (band * threads * (.34h + .5h * front) + glint)), 0);
            }
            ENDHLSL
        }
    }
}
