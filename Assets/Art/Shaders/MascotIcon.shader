// The icon on the belly of the mascot, shown on LEDs like its face
Shader "SolAR/Mascot Icon"
{
    Properties
    {
        [MainTexture] _BaseMap("Icon", 2D) = "white" {}
        [MainColor] _BaseColor("Color", Color) = (0.86, 0.97, 1, 1)
        _Leds("LEDs Across", Float) = 28
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "MascotLed.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                float4 _BaseMap_TexelSize;
                half4 _BaseColor;
                float _Leds;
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
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                Led led = LedAt(input.uv * _Leds);
                // The mip level in which one texel is as large as one LED
                float level = log2(max(_BaseMap_TexelSize.z / _Leds, 1));
                half atLed = SAMPLE_TEXTURE2D_LOD(_BaseMap, sampler_BaseMap, led.center / _Leds, level).a;
                half smoothIcon = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).a;
                half on = lerp(smoothIcon, atLed, led.detail) * _BaseColor.a;
                half light = on * (led.light * .85h + .22h);
                return half4(_BaseColor.rgb * light, saturate(light));
            }
            ENDHLSL
        }
    }
}
