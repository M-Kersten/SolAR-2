// Lines on a rough stone, drawn with a piece of graphite (see StoneDrawing.cs). The grains that stick out get black first, so a light line has holes in it.
Shader "SolAR/Stone Drawing"
{
    Properties
    {
        [NoScaleOffset] _Drawing("How dark each place is", 2D) = "black" {}
        _Ink("Graphite", Color) = (.028, .028, .031, 1)
        _Size("Of the stone (metres)", Vector) = (.9, .84, 0, 0)
        _Grain("From one grain to the next (metres)", Float) = .0021
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Size;
                half4 _Ink;
                float _Grain;
            CBUFFER_END

            TEXTURE2D(_Drawing);
            SAMPLER(sampler_Drawing);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 place : TEXCOORD0;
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
                output.place = input.place;
                return output;
            }

            float Dice(float2 cell)
            {
                float3 mixed = frac(cell.xyx * float3(.1031, .1030, .0973));
                mixed += dot(mixed, mixed.yzx + 33.33);
                return frac((mixed.x + mixed.y) * mixed.z);
            }

            /// Hills and holes of the stone, from 0 to 1
            float Rough(float2 place)
            {
                float2 cell = floor(place), inside = place - cell;
                inside *= inside * (3 - 2 * inside);
                return lerp(lerp(Dice(cell), Dice(cell + float2(1, 0)), inside.x), lerp(Dice(cell + float2(0, 1)), Dice(cell + 1), inside.x), inside.y);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half dark = SAMPLE_TEXTURE2D(_Drawing, sampler_Drawing, input.place).r;
                // Most of the stone is empty
                clip(dark - .01h);
                float2 grains = input.place * _Size.xy / _Grain;
                half rough = half(Rough(grains) * .62 + Rough(grains * 2.7 + 7.3) * .38);
                half ink = smoothstep(rough * .62h, rough * .62h + .30h, dark) * .93h;
                return half4(_Ink.rgb * ink, ink);
            }
            ENDHLSL
        }
    }
}
