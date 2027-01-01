// The light that falls on the film of a camera while its shutter is open. LongExposure.cs adds the light of every frame with
// this, so what stays in its place becomes clear, and what moves becomes a stripe. It never draws on the screen.
Shader "SolAR/Long Exposure"
{
    Properties
    {
        [NoScaleOffset] _Moon("Moon", 2D) = "black" {}
        _Cool("Blue Star", Color) = (.72, .84, 1, 1)
        _Warm("Orange Star", Color) = (1, .80, .58, 1)
    }

    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZTest Always
        ZWrite Off
        Cull Off

        HLSLINCLUDE
        #pragma target 3.0
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "LongExposure.hlsl"

        /// Width and height
        #define SHAPE float2(4. / 3, 1)

        half _Amount;
        float _Grain;

        /// A picture has its first line at the top on most graphics chips, and Unity doesn't turn it over for a place like this
        float4 OnFilm(float2 place)
        {
            #if UNITY_UV_STARTS_AT_TOP
            place.y = -place.y;
            #endif
            return float4(place, .5, 1);
        }

        float Hash(float2 pixel)
        {
            float3 p = frac(float3(pixel.xyx) * .1031);
            p += dot(p, p.yzx + 33.33);
            return frac((p.x + p.y) * p.z);
        }

        /// A film has grain. It is also needed: the light of one frame is so little that it would be rounded off, and in the
        /// end that would show as steps
        half Grain(float4 pixel)
        {
            return lerp(.45, 1.55, Hash(pixel.xy + frac(_Grain) * 719));
        }
        ENDHLSL

        Pass
        {
            Name "Moon"
            Blend One One

            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment

            TEXTURE2D(_Moon);
            SAMPLER(sampler_Moon);
            /// The middle of the moon, and half its size. The film goes from -1 to 1
            float4 _Place;

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            Varyings Vertex(uint corner : SV_VertexID)
            {
                const float2 Corners[6] = { float2(0, 0), float2(0, 1), float2(1, 1), float2(0, 0), float2(1, 1), float2(1, 0) };
                Varyings output;
                output.uv = Corners[corner];
                output.positionCS = OnFilm(_Place.xy + (output.uv * 2 - 1) * _Place.zw);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 moon = SAMPLE_TEXTURE2D(_Moon, sampler_Moon, input.uv);
                return half4(moon.rgb * (moon.a * _Amount * Grain(input.positionCS)), 0);
            }
            ENDHLSL
        }

        Pass
        {
            Name "Stars"
            Blend One One

            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment

            /// From a direction in the sky to the film: in the last frame and in this one
            float4x4 _Before;
            float4x4 _Now;
            half4 _Cool;
            half4 _Warm;

            /// Of half the height of the film
            #define STAR .013

            struct Attributes
            {
                float3 direction : POSITION;
                /// Of the square around the star, from -1 to 1
                float2 corner : TEXCOORD0;
                /// Brightness, and how warm the color is
                float2 light : TEXCOORD1;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// Along the way of the star and beside it, and how long that way is
                float3 place : TEXCOORD0;
                half3 color : TEXCOORD1;
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                float3 before = mul((float3x3)_Before, input.direction);
                float3 now = mul((float3x3)_Now, input.direction);
                bool isAhead = before.z > .3 && now.z > .3;
                float2 from = before.xy / max(before.z, .3) * SHAPE;
                float2 to = now.xy / max(now.z, .3) * SHAPE;
                float way = length(to - from);
                float2 along = way > 1e-5 ? (to - from) / way : float2(1, 0);
                float2 beside = float2(-along.y, along.x);

                bool isEnd = input.corner.x > 0;
                float2 place = (isEnd ? to : from) + (along * input.corner.x + beside * input.corner.y) * STAR;
                output.positionCS = isAhead ? OnFilm(place / SHAPE) : float4(5, 5, .5, 1);
                output.place = float3((isEnd ? way : 0) + input.corner.x * STAR, input.corner.y * STAR, way) / STAR;
                output.color = lerp(_Cool.rgb, _Warm.rgb, input.light.y) * (input.light.x * _Amount);
                return output;
            }

            /// All the light of a star up to here, along its way. It is about the integral of exp(-5 * x * x)
            float LightUpTo(float x)
            {
                return .396 * tanh(2.69 * x);
            }

            /// Where the lines of two frames meet, the light of both adds up to exactly one line, so it has no beads
            half4 Fragment(Varyings input) : SV_Target
            {
                float way = max(input.place.z, .04);
                float light = (LightUpTo(input.place.x) - LightUpTo(input.place.x - way)) / way;
                return half4(input.color * (light * exp(-input.place.y * input.place.y * 5) * Grain(input.positionCS)), 0);
            }
            ENDHLSL
        }

        Pass
        {
            Name "Develop"
            Blend One Zero

            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment

            TEXTURE2D(_Film);
            SAMPLER(sampler_Film);

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            Varyings Vertex(uint corner : SV_VertexID)
            {
                Varyings output;
                output.uv = float2((corner << 1) & 2, corner & 2);
                output.positionCS = OnFilm(output.uv * 2 - 1);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 picture = Develop(SAMPLE_TEXTURE2D(_Film, sampler_Film, input.uv).rgb);
                // Night on a photo is never quite black, and darker in the corners
                float2 toCorner = input.uv * 2 - 1;
                half edge = 1 - .3 * dot(toCorner, toCorner) * .5;
                half grain = Hash(input.positionCS.xy) - .5;
                picture = lerp(half3(.0075, .0105, .0125), 1, picture) * edge;
                return half4(max(0, picture + grain * .012 * (.25 + picture)), 1);
            }
            ENDHLSL
        }
    }
}
