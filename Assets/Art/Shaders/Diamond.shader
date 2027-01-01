// A diamond in the hand of the player. For every pixel this follows the light: into the stone, from facet to facet, and out again. Red, green
// and blue leave in a slightly different direction, and that makes the colors. The object is a ball of 1 radius, with flat sides.
Shader "SolAR/Diamond"
{
    Properties
    {
        [NoScaleOffset] _Painting("What is around it (360 x 180 degrees)", 2D) = "black" {}
        _Light("How bright that is", Range(0, 4)) = 1.7
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Diamond.hlsl"

            /// The same as in DiamondShape
            #define FACETS 18
            #define BOUNCES 3

            half _Light;
            /// Normal and distance from the middle
            float4 _Facets[FACETS];
            /// Where the lanterns are, seen from the diamond. W is how bright they are
            float4 _Lanterns[4];
            float4x4 _ToPainting;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 view : TEXCOORD1;
                nointerpolation float3 normal : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.positionOS.xyz;
                output.view = input.positionOS.xyz - TransformWorldToObject(GetCameraPositionWS());
                output.normal = input.normalOS;
                return output;
            }

            /// The light of the sea, a bit stronger than it is
            static const half3 Glow = half3(.030, .085, .092);

            half3 Around(float3 way, half blur)
            {
                float3 outside = mul((float3x3)_ToPainting, way);
                half3 color = PaintingAt(outside, blur) * _Light + Glow * saturate(outside.y * .5 + .6) + half3(.95h, 1, 1) * (Sparks(outside, 260) * 5 + Sparks(outside, 24) * .16h);
                for (int i = 0; i < 4; i++)
                {
                    half straight = saturate(dot(way, _Lanterns[i].xyz));
                    color += LanternColor * (_Lanterns[i].w * (pow(straight, 900) * 30 + pow(straight, 60) * .6h));
                }
                return color;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float3 normal = normalize(input.normal);
                float3 view = normalize(input.view);
                half mirror = DiamondMirror(saturate(-dot(normal, view)));

                float3 way = refract(view, normal, 1 / DiamondIndex);
                float3 place = input.place, side = normal;
                bool isOut = false;
                [unroll] for (int bounce = 0; bounce < BOUNCES; bounce++)
                {
                    if (isOut)
                        continue;

                    float nearest = 1e3;
                    [unroll] for (int i = 0; i < FACETS; i++)
                    {
                        float speed = dot(_Facets[i].xyz, way);
                        float away = (_Facets[i].w - dot(_Facets[i].xyz, place)) / max(speed, 1e-4);
                        bool isFirst = speed > 1e-4 && away < nearest;
                        nearest = isFirst ? away : nearest;
                        side = isFirst ? _Facets[i].xyz : side;
                    }
                    place += way * max(0, nearest);
                    // Light that comes from too much aside can't get out, so it bounces back
                    isOut = dot(way, side) > sqrt(1 - 1 / (DiamondIndex * DiamondIndex));
                    if (!isOut)
                        way = reflect(way, side);
                }

                half3 inside;
                if (isOut)
                {
                    float3 red = refract(way, -side, DiamondIndex - .09), green = refract(way, -side, DiamondIndex), blue = refract(way, -side, DiamondIndex + .10);
                    blue = dot(blue, blue) > .1 ? blue : green;
                    inside = half3(Around(red, 3).r, Around(green, 3).g, Around(blue, 3).b);
                }
                else
                    inside = Around(way, 5) * .7h;
                return half4(lerp(inside, Around(reflect(view, normal), 2), mirror), 1);
            }
            ENDHLSL
        }
    }
}
