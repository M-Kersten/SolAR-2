// The rocket of Sputnik, and the arms that hold it. The light is painted on it beforehand, in three layers: the floodlights, its
// own flame, and the night. RocketFireView decides how strong each of them is.
Shader "SolAR/Rocket"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        _FloodColor("Floodlights", Vector) = (1.05, .95, .80, 0)
        _FlameColor("Flame", Vector) = (1.6, .88, .40, 0)
        _NightColor("Night", Vector) = (.20, .27, .42, 0)
        _Shine("How much bare metal shines at its edges", Float) = 1.1
        [Toggle] _Flies("It flies away, and leaves the floodlights behind", Float) = 0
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _FloodColor;
                half4 _FlameColor;
                half4 _NightColor;
                half _Shine;
                half _Flies;
            CBUFFER_END

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            /// How strong the light is: floodlights, flame, night. Of what flies away, and of what stays. Set by RocketFireView
            half4 _RocketLight;
            half4 _PadLight;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                half4 light : COLOR;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 light : COLOR;
                float2 uv : TEXCOORD0;
                half3 normalWS : TEXCOORD1;
                float3 toEye : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(position);
                output.normalWS = half3(TransformObjectToWorldNormal(input.normalOS));
                output.toEye = GetCameraPositionWS() - position;
                output.light = input.light.rgb;
                output.uv = input.uv;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 strength = _Flies > .5h ? _RocketLight.rgb : _PadLight.rgb;
                // The corners have the square root, which leaves more steps for faint light
                half3 light = input.light * input.light * strength;
                half3 color = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb;
                // Metal mirrors most where you look along it, so a round tank has a bright edge. Frost doesn't
                half rim = 1 - saturate(dot(normalize(input.normalWS), half3(normalize(input.toEye))));
                half frost = saturate(dot(color, 1) - 1.4h);
                color += rim * rim * rim * _Shine * (1 - frost) * (.25h + color);
                color *= light.r * _FloodColor.rgb + light.g * _FlameColor.rgb + light.b * _NightColor.rgb;
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
