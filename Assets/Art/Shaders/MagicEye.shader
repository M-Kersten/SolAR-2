// The green eye that old radios had to show how well they hear something: a lamp with a dark slice, that closes when the
// sound gets better. On a flat square.
Shader "SolAR/Magic Eye"
{
    Properties
    {
        [MainColor] _BaseColor("Light", Color) = (.25, 1, .48, 1)
        _Glass("Glass When It Is Off", Color) = (.012, .030, .020, 1)
        _Signal("How Well It Hears", Range(0, 1)) = 0
        _Lit("Lit", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            // In half a slice, in radians
            #define WIDEST 1.05h
            #define NARROWEST .04h

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                half4 _Glass;
                half _Signal;
                half _Lit;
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
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.uv * 2 - 1;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half away = length(input.place);
                // From the bottom, the same to the left and to the right
                half angle = atan2(abs(input.place.x), -input.place.y);
                half slice = lerp(WIDEST, NARROWEST, _Signal);
                half glow = smoothstep(slice - .07h, slice + .07h, angle) * (.62h + .38h * away);
                // Never quite black
                glow = max(glow, .10h);
                // A dark cap in the middle
                glow *= smoothstep(.30h, .38h, away);
                half3 color = lerp(_Glass.rgb, _BaseColor.rgb * glow, _Lit);
                return half4(color, 1 - smoothstep(.93h, 1, away));
            }
            ENDHLSL
        }
    }
}
