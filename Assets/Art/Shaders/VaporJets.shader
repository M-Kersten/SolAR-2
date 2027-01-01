// Water that comes out of something as gas, where there is no air. Nothing holds it back, so it goes in straight lines and gets thinner and thinner.
// Every jet is a ribbon that turns around its own length to face the player. It opens and closes in its own time.
Shader "SolAR/Vapor Jets"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Color("Color", Color) = (.94, .97, 1, .62)
        _Length("Length, in metres", Float) = .2
        _Narrow("Half its width at the start, in metres", Float) = .0011
        _Wide("Half its width at the end, in metres", Float) = .021
        _Strength("Strength", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha, Zero One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Length;
                float _Narrow;
                float _Wide;
                half _Strength;
            CBUFFER_END

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            /// How often a second the streaks in it go past
            static const float Speed = 1.1;

            struct Attributes
            {
                float4 positionOS : POSITION;    // Where it comes out
                float3 normalOS : NORMAL;        // Where it goes
                float2 place : TEXCOORD0;        // Across from -1 to 1, along from 0 to 1
                float2 jet : TEXCOORD1;          // Its own number from 0 to 1, its part of the length
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;        // Across, along, its own number
                half power : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float number = input.jet.x;
                float along = input.place.y;
                float beat = sin(_Time.y * lerp(1.7, 3.9, frac(number * 7.31)) + number * 43);
                float open = smoothstep(-.35, .6, beat) * saturate(_Strength * 2.2 - frac(number * 3.7) * 1.1);

                float3 way = normalize(TransformObjectToWorldDir(input.normalOS));
                float3 position = TransformObjectToWorld(input.positionOS.xyz) + way * (_Length * input.jet.y * (.4 + .6 * open) * along);
                float3 toEye = GetCameraPositionWS() - position;
                float3 side = cross(way, toEye);
                float aside = length(side);
                position += side / max(aside, 1e-4) * (input.place.x * lerp(_Narrow, _Wide * input.jet.y, along));

                output.positionCS = TransformWorldToHClip(position);
                output.place = float3(input.place.x, along, number);
                // A ribbon that comes straight at the player has no good side to show
                output.power = half(open * smoothstep(.15, .55, aside / max(length(toEye), 1e-4)));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half along = half(input.place.y);
                half across = 1 - half(input.place.x * input.place.x);
                float2 stream = float2(input.place.x * .09 + input.place.z * 3.7, along * .14 - _Time.y * Speed + input.place.z);
                half noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, stream).r;
                // It is the same gas, but wider. So there is less of it on every spot
                half thin = (1 - along) * (1 - along) / (1 + 2.5h * along);
                half alpha = saturate(across * across * thin * (.35h + 1.3h * noise) * input.power * _Color.a);
                return half4(_Color.rgb * alpha, alpha);
            }
            ENDHLSL
        }
    }
}
