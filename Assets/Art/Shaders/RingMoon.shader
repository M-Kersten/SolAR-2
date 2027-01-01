// A small moon in the rings of Saturn: a loose heap of ice. In the picture (see ring_moon.py) is which way the ice faces, in the axes of the moon.
// Ice from the ring falls on its middle, so it gets a belt there and looks like ravioli. Daphnis and Pan are like that.
Shader "SolAR/Ring Moon"
{
    Properties
    {
        [NoScaleOffset] _Faces("Which way the ice faces (RGB), how light it is (A)", 2D) = "bump" {}
        _Ice("Colour of the ice", Color) = (.95, .91, .83, 1)
        _Bright("Brightness in the sunlight", Float) = 1.2
        [HDR] _Fill("Light of the planet and of the rings", Color) = (.095, .083, .062, 1)
        _ToPlanet("To the planet, in the world", Vector) = (0, 0, 1, 0)
        _Belt("How much ice lies around its middle", Range(0, 1)) = 0
        [HideInInspector] _Glow("While the player points at it", Float) = 0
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_Faces);
            SAMPLER(sampler_Faces);

            CBUFFER_START(UnityPerMaterial)
                half4 _Ice;
                half4 _Fill;
                float4 _ToPlanet;
                half _Bright;
                half _Belt;
                half _Glow;
            CBUFFER_END

            // Compared to the radius of the moon
            static const float BeltHeight = .30;
            static const float BeltWidth = .15;
            static const float Flat = .80;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 way : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 position = input.positionOS.xyz;
                float3 way = normalize(position);
                float belt = _Belt * exp(-pow(way.y / BeltWidth, 2));
                position.y *= lerp(1, Flat, _Belt);
                position.xz *= 1 + BeltHeight * belt;
                output.positionCS = TransformObjectToHClip(position);
                output.uv = input.uv;
                output.way = way;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 ice = SAMPLE_TEXTURE2D(_Faces, sampler_Faces, input.uv);
                float3 way = normalize(input.way);
                float belt = _Belt * exp(-pow(way.y / BeltWidth, 2));
                // The belt is of fine powder, so it is smooth
                float3 normal = lerp(ice.rgb * 2 - 1, way, belt * .6);
                normal.y = normal.y / lerp(1, Flat, _Belt) + 2 * way.y / (BeltWidth * BeltWidth) * BeltHeight * belt;
                half3 face = TransformObjectToWorldNormal(normalize(normal));
                half3 smoothFace = TransformObjectToWorldNormal(way);
                Light sun = GetMainLight();
                half lit = saturate(dot(face, sun.direction)) * smoothstep(-.12h, .12h, dot(smoothFace, sun.direction));
                half3 tone = _Ice.rgb * lerp(ice.a, .92h, belt * .7h);
                half3 color = tone * (sun.color * lit * _Bright + _Fill.rgb * (1.1h + .8h * dot(face, _ToPlanet.xyz)) * ice.a) * (1 + _Glow);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
