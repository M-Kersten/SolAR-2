// The glass of a lantern to hold in a hand, with the flame behind it. The same flame as in the lanterns of a deck, see Prop.shader
Shader "SolAR/Hand Lamp"
{
    Properties
    {
        [MainColor] _Glass("Glass with nothing behind it", Color) = (.030, .040, .046, 1)
        _Flame("Flame: from, to, half its width (metres)", Vector) = (-.182, -.120, .0105, 0)
        _Lit("How bright it burns", Range(0, 1.6)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Glass;
                float4 _Flame;
                half _Lit;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD0;
                float3 normalOS : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.positionOS = input.positionOS.xyz;
                output.normalOS = input.normalOS;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // Where the line from the eye comes closest to the middle of the lantern
                float3 eye = TransformWorldToObject(GetCameraPositionWS());
                float3 along = input.positionOS - eye;
                float closest = -dot(eye.xz, along.xz) / max(dot(along.xz, along.xz), 1e-6);
                float3 place = eye + along * closest;
                float height = (place.y - _Flame.x) / (_Flame.y - _Flame.x);
                float tip = saturate(height);
                float2 miss = place.xz - .0026 * sin(_Time.y * float2(5.3, 7.9)) * tip * tip;
                float width = _Flame.z * (.35 + 1.9 * sqrt(tip) * (1 - tip));
                half flame = exp(-dot(miss, miss) / (width * width)) * smoothstep(-.18, .12, height) * smoothstep(1.25, .8, height);
                // Old glass is a bit milky, so all of it glows, most of all close to the flame
                float2 away = float2(length(miss) / .034, (height - .45) / 1.3);
                half milk = exp(-dot(away, away));
                half edge = 1 - abs(dot(normalize(input.normalOS), normalize(along)));
                half3 color = _Glass.rgb * (1 + 1.6h * edge * edge * edge);
                color += _Lit * (flame * half3(1.6, 1.15, .55) + milk * half3(.78, .29, .045) + half3(.13, .045, .008));
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
