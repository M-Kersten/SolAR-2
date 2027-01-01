// The net of sunlight that waves throw on things under water. It is a second, very thin coat over the deck, only while the deck is on the bottom
// of the sea. Two copies of one picture move over each other, and where both are bright there is a line of light.
Shader "SolAR/Water Net"
{
    Properties
    {
        [NoScaleOffset] _Net("Net Of Light (goes on at every side)", 2D) = "black" {}
        [HDR] _Color("Light", Color) = (.5, .8, .75, 1)
        _Mesh("Size Of The Picture (metres)", Float) = 1.7
        _ToSun("To The Sun (XYZ)", Vector) = (.33, .85, .42, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-120" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Net);
            SAMPLER(sampler_Net);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float4 _ToSun;
                float _Mesh;
            CBUFFER_END

            /// How thick the coat is, in metres
            static const float Coat = .0012;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 places : TEXCOORD0;
                half light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 normalWS = TransformObjectToWorldNormal(input.normalOS);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz) + normalWS * Coat;
                output.positionCS = TransformWorldToHClip(positionWS);
                float3 toSun = TransformObjectToWorldDir(_ToSun.xyz);
                // Along the rays of the sun, so it also runs down a post
                float2 place = (positionWS.xz - toSun.xz / toSun.y * positionWS.y) / _Mesh;
                output.places = float4(place + _Time.y * float2(.021, .013), place * 1.19 + .37 - _Time.y * float2(.016, .024));
                output.light = saturate(dot(normalWS, toSun));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half light = min(SAMPLE_TEXTURE2D(_Net, sampler_Net, input.places.xy).r, SAMPLE_TEXTURE2D(_Net, sampler_Net, input.places.zw).r);
                return half4(_Color.rgb * (light * input.light), 0);
            }
            ENDHLSL
        }
    }
}
