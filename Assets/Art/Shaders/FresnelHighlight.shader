// The toolkit's own version of this shader only works in the built-in render pipeline. It has the same properties, so
// the pinch pointer can still light up its rim.
Shader "SolAR/Fresnel Highlight"
{
    Properties
    {
        _BaseColor ("Base Color", Color) = (0, 0, 0, 1)
        _RimColor ("Rim Color", Color) = (1, 1, 1, 1)
        [PowerSlider(4)] _RimPower ("Rim Power", Range(0.25, 10)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
            half4 _RimColor;
            half _RimPower;
            CBUFFER_END

            struct Attributes
            {
                float4 position : POSITION;
                float3 normal : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 position : SV_POSITION;
                half3 normal : TEXCOORD0;
                float3 toCamera : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                const float3 world = TransformObjectToWorld(input.position.xyz);
                output.position = TransformWorldToHClip(world);
                output.normal = TransformObjectToWorldNormal(input.normal);
                output.toCamera = GetWorldSpaceViewDir(world);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                const half facing = saturate(dot(normalize(input.normal), normalize(input.toCamera)));
                // Opaque, so passthrough never shows through it.
                return half4(_BaseColor.rgb + _RimColor.rgb * pow(1 - facing, _RimPower), 1);
            }
            ENDHLSL
        }
    }
}
