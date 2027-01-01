// The light that a diamond throws around: small streaks from red to violet, on whatever is there. PrismLightView says where they are.
Shader "SolAR/Prism Light"
{
    Properties
    {
        _Strength("How bright they are", Range(0, 4)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            /// The same as in PrismLightView
            #define SPOTS 128

            half _Strength;
            /// In the world: where it is red, and how bright it is
            float4 _Starts[SPOTS];
            /// Where it is violet, and how wide it is. Below 0 when it lies on the deck
            float4 _Ends[SPOTS];

            struct Attributes
            {
                /// Along the streak (-1 to 1), beside it (-1 to 1), and which one it is
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 place : TEXCOORD0; // along it from 0 to 1, beside it, and how bright
                half cap : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                int spot = (int)(input.positionOS.z + .5);
                float3 start = _Starts[spot].xyz, end = _Ends[spot].xyz;
                float wide = abs(_Ends[spot].w);
                float3 middle = (start + end) * .5, along = (end - start) * .5;
                float reach = max(length(along), 1e-4);
                along /= reach;
                float3 facing = _Ends[spot].w < 0 ? float3(0, 1, 0) : normalize(GetCameraPositionWS() - middle);
                float3 beside = normalize(cross(facing, along) + 1e-5);
                float full = reach + wide;
                float3 position = middle + along * (input.positionOS.x * full) + beside * (input.positionOS.y * wide);
                output.positionCS = TransformWorldToHClip(position);
                output.place = half3(input.positionOS.x * full / reach * .5 + .5, input.positionOS.y, _Starts[spot].w);
                output.cap = wide / reach * .5;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half along = input.place.x;
                half t = saturate(along);
                half3 color = saturate(half3(1.30h - t * 3.1h + 4 * saturate(t - .84h), 1.20h - abs(t - .43h) * 3.4h, t * 3.1h - 1.35h));
                half beyond = max(0, max(-along, along - 1)) / input.cap;
                half away = beyond * beyond + input.place.y * input.place.y;
                half soft = saturate(1 - away);
                half core = soft * soft * soft;
                color = lerp(color, half3(1, .97h, .92h), .30h * core * saturate(1 - abs(t - .5h) * 3));
                return half4(color * ((core * .8h + soft * .2h) * input.place.z * _Strength), 0);
            }
            ENDHLSL
        }
    }
}
