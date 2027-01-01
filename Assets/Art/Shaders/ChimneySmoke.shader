// Smoke from a chimney far away: one tall strip that always looks at the player. It goes straight up in the cold, still air, and higher up a bit of
// wind takes it along.
Shader "SolAR/Chimney Smoke"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise (goes on at every side)", 2D) = "grey" {}
        _Color("Color (A: how thick)", Color) = (.12, .19, .20, .5)
        _Warm("Color At The Chimney", Color) = (.35, .22, .12, 1)
        _High("How High (metres)", Float) = 13
        _Wide("Width: At The Chimney, At The Top (metres)", Vector) = (.5, 3.2, 0, 0)
        _Wind("Where The Top Goes (XYZ, metres)", Vector) = (4, 0, 1, 0)
        _Rise("How Fast (metres per second)", Float) = .7
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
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
                half4 _Warm;
                float4 _Wide;
                float4 _Wind;
                float _High;
                float _Rise;
            CBUFFER_END

            struct Attributes
            {
                /// X from -1 to 1 across, Y from 0 at the chimney to 1 at the top
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float up = input.positionOS.y;
                // It curls, and the curls go up with it
                float time = _Time.y * _Rise / _High * TWO_PI;
                float3 bend = float3(sin(up * 7 - time * 1.1) + .5 * sin(up * 15 - time * 2.3), 0, cos(up * 6 - time)) * (.55 * up);
                float3 middle = float3(0, _High * up, 0) + _Wind.xyz * (up * up) + bend;
                float3 positionWS = TransformObjectToWorld(middle);
                float3 view = PlayerPosition() - positionWS;
                float3 right = normalize(float3(view.z, 0, -view.x));
                positionWS += right * (input.positionOS.x * lerp(_Wide.x, _Wide.y, up));
                output.positionCS = TransformWorldToHClip(positionWS);
                output.place = input.positionOS.xy;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float up = input.place.y;
                float2 place = float2(input.place.x * lerp(.05, .17, up), up * .9);
                half large = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place - float2(0, _Time.y * _Rise / _High * .9)).r;
                half small = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place * 2.7 - float2(.3, _Time.y * _Rise / _High * 2.9)).r;
                half across = 1 - input.place.x * input.place.x;
                half thick = saturate(across * 1.5h - .55h + (large - .5h) * 1.1h + (small - .5h) * .6h) * across;
                thick *= smoothstep(0, .03h, up) * (1 - up) * (1 - up * .4h);
                half3 color = lerp(_Warm.rgb, _Color.rgb, saturate(up * 9));
                return half4(color * (.8h + .5h * large), saturate(thick * _Color.a * 1.6h));
            }
            ENDHLSL
        }
    }
}
