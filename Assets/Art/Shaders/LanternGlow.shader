// The light of a lantern: a ball of glow around its glass, that looks the same from all sides
Shader "SolAR/Lantern Glow"
{
    Properties
    {
        [MainColor] _BaseColor("Color", Color) = (1, .62, .26, 1)
        _Glass("Size of the glass (part of the ball)", Range(.05, 1)) = .24
        _Haze("Glow around it", Range(0, 1)) = .15
        [HideInInspector] _Lit("Lit", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half4 _BaseColor;
            half _Glass;
            half _Haze;
            half _Lit;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // 0 in the middle of the ball, 1 at its edge
                half away = length(cross(normalize(input.normalWS), GetWorldSpaceNormalizeViewDir(input.positionWS)));
                half glass = exp(-away * away / (_Glass * _Glass));
                half haze = _Haze * (1 - away) * (1 - away);
                return half4((_BaseColor.rgb * (glass + haze) + glass * glass * .35h) * _Lit, 0);
            }
            ENDHLSL
        }
    }
}
