// Beams of sunlight in the water. Each of them comes and goes, because the waves above it move.
Shader "SolAR/Sun Beams"
{
    Properties
    {
        [HDR] _Color("Light", Color) = (.16, .24, .22, 1)
        _Round("From One Moment To The Next (seconds)", Float) = 9
        _Wander("How Far They Wander (metres)", Float) = .55
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Round;
                float _Wander;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 beam : TEXCOORD0;
                /// Its own moment, and how bright it is
                float2 light : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half2 beam : TEXCOORD0;
                half light : TEXCOORD1;
                half2 threads : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                // The waves that make a beam move on, and the beam goes along
                float own = input.light.x * TWO_PI;
                float3 place = input.positionOS.xyz + float3(sin(_Time.y * .17 + own), 0, cos(_Time.y * .13 + own * 2)) * _Wander;
                output.positionCS = TransformObjectToHClip(place);
                output.beam = half2(input.beam.x * 2 - 1, input.beam.y);
                output.threads = half2(own * 3 + _Time.y * .31, own * 5 - _Time.y * .23);
                half wave = sin((_Time.y / _Round + input.light.x) * TWO_PI) * .5 + .5;
                output.light = input.light.y * wave * wave;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half across = 1 - input.beam.x * input.beam.x;
                half along = smoothstep(0, .35h, input.beam.y) * smoothstep(1, .55h, input.beam.y);
                // One beam is many thin ones beside each other
                half thin = .62h + .22h * sin(input.beam.x * 7 + input.threads.x) + .16h * sin(input.beam.x * 13 + input.threads.y);
                return half4(_Color.rgb * (across * across * along * input.light * thin * 1.5h), 0);
            }
            ENDHLSL
        }
    }
}
