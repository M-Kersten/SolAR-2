// Loose wisps of cloud that turn to the player. Drawn together by DriftingWispsView.
Shader "SolAR/Wisp"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Four wisps", 2D) = "white" {}
        [MainColor] _BaseColor("Color", Color) = (1, 1, 1, 1)
        _NearFade("Gone at / whole from (metres)", Vector) = (1.6, 3.4, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            float2 _NearFade;
            half3 _BaseColor;
            /// Set by ThunderstormView and MovingShadowView
            half4 _PassingLight;

            /// Which of the four wisps (xy) and how much of it is visible (z)
            UNITY_INSTANCING_BUFFER_START(Wisps)
                UNITY_DEFINE_INSTANCED_PROP(float4, _Wisp)
            UNITY_INSTANCING_BUFFER_END(Wisps)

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
                half visible : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float4 wisp = UNITY_ACCESS_INSTANCED_PROP(Wisps, _Wisp);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = (input.uv + wisp.xy) * .5;
                output.visible = wisp.z * smoothstep(_NearFade.x, _NearFade.y, distance(positionWS, _WorldSpaceCameraPos));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 color = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                color.rgb *= _BaseColor + _PassingLight.rgb;
                color.a *= input.visible;
                return color;
            }
            ENDHLSL
        }
    }
}
