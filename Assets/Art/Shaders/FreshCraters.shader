// Craters that were not there when the player came. They are painted on a second picture of the same ground, and that shows around every place where
// a stone fell. It lies a tiny bit in front of the painted ground.
Shader "SolAR/Fresh Craters"
{
    Properties
    {
        [NoScaleOffset] _Painting("The ground with the craters", 2D) = "grey" {}
        _Part("Where that is in the painting of 360 degrees (X Y Width Height)", Vector) = (0, 0, 1, 1)
        [Header(Middle of a crater. In W how far it shows in metres and 0 is nothing)]
        _First("First", Vector) = (0, 0, 0, 0)
        _Second("Second", Vector) = (0, 0, 0, 0)
        _Third("Third", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        // After the painted ground
        Tags { "RenderType" = "Transparent" "Queue" = "Geometry+20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Part;
                float4 _First;
                float4 _Second;
                float4 _Third;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                return output;
            }

            /// How much of a crater shows here. Its dust lies further out on one side than on the other
            half Shown(float4 crater, float3 place)
            {
                half shown = 0;
                UNITY_BRANCH
                if (crater.w > 0)
                {
                    float2 away = place.xz - crater.xz;
                    float around = atan2(away.x, away.y);
                    float ragged = 1 + .12 * sin(around * 5 + crater.x * 3) + .07 * sin(around * 11 + crater.z);
                    shown = 1 - smoothstep(.62, 1, length(away) / crater.w * ragged);
                }

                return shown;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half shown = max(Shown(_First, input.fromPainter), max(Shown(_Second, input.fromPainter), Shown(_Third, input.fromPainter)));
                float2 part = (PlaceInPainting(input.fromPainter) - _Part.xy) / _Part.zw;
                float2 inside = smoothstep(0, .02, part) * smoothstep(0, .02, 1 - part);
                return half4(SAMPLE_TEXTURE2D(_Painting, sampler_Painting, part).rgb, shown * inside.x * inside.y);
            }
            ENDHLSL
        }
    }
}
