// The fine dust around young Uranus: a wide flat disk before the hit, and later the narrow rings that it has now. The object lies in the plane of
// the equator and has the size of the planet.
Shader "SolAR/Young Ring"
{
    Properties
    {
        _Color("Color of the dust", Color) = (.52, .49, .45, 1)
        _Dust("How much there is of the wide disk", Range(0, 1)) = 1
        _Rings("How much there is of the narrow rings", Range(0, 1)) = 0
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-28" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half3 _Color;
            half _Dust;
            half _Rings;
            float3 _Sun;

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

            /// Between 0 and 1, and smooth
            half Uneven(float x)
            {
                float2 steps = floor(x) + float2(0, 1);
                float2 value = frac(sin(steps * 127.1) * 43758.5453);
                float part = frac(x);
                return lerp(value.x, value.y, part * part * (3 - 2 * part));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float radius = length(input.place.xz), pixel = fwidth(radius);
                half fine = saturate(1 - pixel * 24);
                half dust = smoothstep(1.28, 1.55, radius) * smoothstep(2.62, 2.05, radius);
                dust *= .30h + .34h * Uneven(radius * 9) + .30h * Uneven(radius * 31) * fine;
                half cover = dust * _Dust;

                // From the middle of the planet, in its radii. They are drawn wider than they really are
                static const float Places[10] = { 1.637, 1.652, 1.666, 1.750, 1.786, 1.846, 1.863, 1.890, 1.957, 2.001 };
                UNITY_BRANCH
                if (_Rings > 0)
                {
                    half rings = 0;
                    for (int i = 0; i < 10; i++)
                    {
                        float wide = i == 9 ? .008 : .0022;
                        float shown = max(wide, pixel * .75);
                        rings = max(rings, (i == 9 ? .85h : .5h) * wide / shown * smoothstep(shown + pixel, shown - pixel * .25, abs(radius - Places[i])));
                    }
                    cover = max(cover, rings * _Rings);
                }

                // The shadow of the planet
                float before = dot(input.place, _Sun);
                half lit = before < 0 ? smoothstep(.97, 1.03, length(input.place - _Sun * before)) : 1;
                return half4(_Color * (.04h + lit), cover);
            }
            ENDHLSL
        }
    }
}
