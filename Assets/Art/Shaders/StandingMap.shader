// A folded paper map as high as a house (see StandingMapView.cs). The sun shines on it, and through it from behind. What the player draws on it is
// graphite on rough paper. When it opens, wet paint spreads over it, and behind that the paper is gone.
Shader "SolAR/Standing Map"
{
    Properties
    {
        [NoScaleOffset] _Map("What is printed on it, and in alpha how thick the paper is", 2D) = "white" {}
        [NoScaleOffset] _Drawing("How dark each place is", 2D) = "black" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Size("Of the paper (metres)", Vector) = (25.7, 8.8, 0, 0)
        _SunColor("Sun", Color) = (1, .955, .885, 1)
        _Through("Of the sun, through the paper", Color) = (.52, .43, .30, 1)
        _Around("From all sides, most of it from the bright ice", Color) = (.33, .345, .35, 1)
        _Graphite("Graphite", Color) = (.055, .06, .07, 1)
        _Paint("Wet paint", Color) = (.16, .40, .50, 1)
        _Pencil("How much of the drawing there is", Range(0, 1)) = 1
        _Front("Where it opens (X Y, metres), and how far (Z)", Vector) = (0, 0, -9, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "TransparentCutout" "Queue" = "AlphaTest" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Size;
                float4 _Front;
                half4 _SunColor;
                half4 _Through;
                half4 _Around;
                half4 _Graphite;
                half4 _Paint;
                half _Pencil;
            CBUFFER_END

            TEXTURE2D(_Map);
            SAMPLER(sampler_Map);
            TEXTURE2D(_Drawing);
            SAMPLER(sampler_Drawing);
            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                /// Red: the sun on this side. Green: on the other side. Blue: how much gets here from all sides
                half4 light : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                output.light = input.light.rgb;
                return output;
            }

            /// The hills and holes of drawing paper. The hills get the graphite first
            half Rough(float2 place)
            {
                return SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place * 2.9).r * .6h + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place * 7.7 + .3).r * .4h;
            }

            float Dice(float2 cell)
            {
                float3 mixed = frac(cell.xyx * float3(.1031, .1030, .0973));
                mixed += dot(mixed, mixed.yzx + 33.33);
                return frac((mixed.x + mixed.y) * mixed.z);
            }

            /// Smooth hills, from 0 to 1. The picture with noise has squares that are too large for the edge of the paint
            float Hills(float2 place)
            {
                float2 cell = floor(place), inside = place - cell;
                inside *= inside * inside * (inside * (inside * 6 - 15) + 10);
                return lerp(lerp(Dice(cell), Dice(cell + float2(1, 0)), inside.x), lerp(Dice(cell + float2(0, 1)), Dice(cell + 1), inside.x), inside.y);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 place = input.uv * _Size.xy;
                half4 map = SAMPLE_TEXTURE2D(_Map, sampler_Map, input.uv);
                half3 light = _SunColor.rgb * input.light.r + _Through.rgb * (input.light.g * (1.35h - map.a)) + _Around.rgb * input.light.b;
                half3 color = map.rgb;

                half dark = SAMPLE_TEXTURE2D(_Drawing, sampler_Drawing, input.uv).r * _Pencil;
                UNITY_BRANCH
                if (dark > .01h)
                {
                    half rough = Rough(place);
                    color = lerp(color, _Graphite.rgb, smoothstep(rough * .60h - .08h, rough * .60h + .22h, dark) * .92h);
                }

                // Most of the time nothing opens
                UNITY_BRANCH
                if (_Front.z > -1)
                {
                    float edge = (Hills(place * .55) - .5) * 1.9 + (Hills(place * 1.7 + 7.3) - .5) * .75 + (Hills(place * 5.3 + 3.1) - .5) * .26;
                    // The first drop is small, so it has a small edge too
                    float away = distance(place, _Front.xy) - _Front.z + edge * saturate(_Front.z * .5);
                    clip(away);
                    // Paint gathers where it stops, and the water runs on
                    half wet = smoothstep(1.7, .05, away + (Hills(place * 1.1 + 9.7) - .5) * .8), rim = smoothstep(.09, .015, away);
                    color *= lerp(1, _Paint.rgb * 1.9h, wet * wet * .75h) * (1 - .62h * rim);
                }

                return half4(color * light, 1);
            }
            ENDHLSL
        }
    }
}
