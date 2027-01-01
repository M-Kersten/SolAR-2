// The dish of 70 metres near Madrid. Its shade was calculated before (Docs/Trips/Earth/source/build_dish.py) and is in its picture, and
// the light of the painted sky comes from the place itself, so it fits the painting while it turns.
Shader "SolAR/Big Dish"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Color, and its own light (A)", 2D) = "white" {}
        _LampColor("Lamps", Color) = (1, .72, .42, 1)
        _SkyShare("Light of the sky", Range(0, 2)) = 1
        _Blink("From one flash of the red lamps to the next (seconds)", Float) = 3.4
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "PlaceLight.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                half4 _LampColor;
                half _SkyShare;
                float _Blink;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                /// 1 for the red lamps that warn aeroplanes
                float blinks : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half3 light : TEXCOORD1;
                half3 lamp : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                float3 normal = TransformObjectToWorldNormal(input.normalOS);
                Light sun = GetMainLight();
                output.light = PlaceLight(normal) * _SkyShare + sun.color * saturate(dot(normal, sun.direction));

                // They glow up and die down slowly, and never go out
                half pulse = .5h - .5h * cos(frac(_Time.y / _Blink) * TWO_PI);
                output.lamp = lerp(_LampColor.rgb, .30h + 1.5h * pulse * pulse, (half)input.blinks);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 skin = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                return half4(skin.rgb * (input.light + input.lamp * skin.a), 1);
            }
            ENDHLSL
        }
    }
}
