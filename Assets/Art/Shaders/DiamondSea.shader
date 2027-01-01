// The dark sea between the icebergs of diamond. It is painted, and the waves pull that painting around a little.
Shader "SolAR/Diamond Sea"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 x 180 degrees)", 2D) = "black" {}
        _Waves("How far the waves pull, in metres", Range(0, 1)) = .16
        _Rings("How bright the rings are where a diamond falls", Range(0, 2)) = .55
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+50" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            half _Waves;
            half _Rings;

            /// In every square one ring at a time, always at another place
            half Rings(float2 at, float size, float time)
            {
                float2 square = floor(at / size);
                float chance = frac(sin(dot(square, float2(12.99, 78.23))) * 437.58);
                float moment = time * (.32 + .16 * chance) + chance * 17;
                float2 place = frac(float2(chance * 37.7, chance * 91.3) + floor(moment) * float2(.618, .755)) * .5 + .25;
                float age = frac(moment) * 2.4;
                float away = length(frac(at / size) - place) * 4;
                half ring = saturate(1 - abs(away - age) * 7) + .5h * saturate(1 - abs(away - age * .62) * 8);
                return ring * saturate(1 - age) * saturate(age * 8);
            }

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 at = input.place.xz;
                float time = _Time.y;
                // Three waves that never fit. Far away they are too small to see
                float2 pull = sin(at.yx * float2(.83, .71) + time * float2(.55, -.47));
                pull += .6 * sin(at * float2(1.9, 1.6) + pull.yx * 1.3 + time * float2(-.8, .9));
                pull += .3 * sin(at.yx * float2(4.1, 3.7) + pull * 1.7 + time * float2(1.5, 1.3));
                float3 place = input.place + float3(pull.x, 0, pull.y) * _Waves;
                float2 spot = PlaceInPainting(place);
                float2 stepX = ddx(spot), stepY = ddy(spot);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                half3 color = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, spot, stepX, stepY).rgb;
                half near = saturate(1.5 - length(at) / 17);
                if (near > 0)
                    color += half3(.42h, .72h, .74h) * ((Rings(at, 2.3, time) + Rings(at.yx + 9.1, 3.1, time * .8)) * near * _Rings);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
