// The light in the glass of a tray with small mirrors, over the painted glass. Every prism is a round light of its own. They catch the laser a bit more or
// less, depending on where the player looks from.
Shader "SolAR/Laser Glass"
{
    Properties
    {
        _Prisms("How many, across and along", Vector) = (20, 15, 0, 0)
        _Color("Color of the laser", Color) = (.25, 1, .35, 1)
        _PointedColor("Color when the player points at it", Color) = (.45, .75, 1, 1)
        _Laser("How bright the laser is", Range(0, 1)) = 0
        _Glow("Light Up", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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

            CBUFFER_START(UnityPerMaterial)
                float4 _Prisms;
                half4 _Color;
                half4 _PointedColor;
                half _Laser;
                half _Glow;
            CBUFFER_END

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
                float3 toEye : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 place = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(place);
                output.uv = input.uv;
                output.toEye = GetCameraPositionWS() - place;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 grid = input.uv * _Prisms.xy;
                float2 inside = frac(grid) * 2 - 1;
                half away = dot(inside, inside);
                half spot = saturate(1 - away);
                float dice = frac(sin(dot(floor(grid), float2(127.1, 311.7))) * 43758.5453);
                // Each prism stands in its own way, so when the head moves other ones light up
                float3 toEye = normalize(input.toEye);
                half catches = .35h + .65h * pow(.5 + .5 * sin(dice * TWO_PI + dot(toEye, float3(31, 23, 37))), 3);
                half3 color = _Color.rgb * (spot * spot * catches * 3.2h + .16h) * _Laser;
                // A white heart, because it is so bright
                color += pow(spot, 6) * catches * 1.6h * _Laser;
                color += _PointedColor.rgb * (spot * .9h + .10h) * _Glow;
                return half4(color, 0);
            }
            ENDHLSL
        }
    }
}
