// A ring of light on a quad. A soft shadow along both sides keeps it clear in front of something bright. Alpha is how much
// of what is behind it goes away, also of the camera picture of the headset.
Shader "SolAR/Light Ring"
{
    Properties
    {
        [MainColor] _Color("Light", Color) = (.55, 1, .62, 1)
        _Radius("Radius (part of the quad)", Range(0, 1)) = .78
        _Width("Width (part of the quad)", Range(0, .2)) = .05
        _Shade("Shadow", Range(0, 1)) = .4
        _Strength("Strength", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half4 _Color;
            half _Radius;
            half _Width;
            half _Shade;
            half _Strength;

            // The softest part of the light and of the shadow, as a part of the quad
            static const half Glow = .05h;
            static const half Shadow = .12h;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromMiddle = input.uv * 2 - 1;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half fromLine = max(0, abs(length(input.fromMiddle) - _Radius) - _Width / 2);
                half light = saturate(1 - fromLine / Glow);
                light *= light;
                half shade = saturate(1 - fromLine / Shadow);
                shade *= shade * _Shade;
                return half4(_Color.rgb * light, max(light, shade)) * _Strength;
            }
            ENDHLSL
        }
    }
}
