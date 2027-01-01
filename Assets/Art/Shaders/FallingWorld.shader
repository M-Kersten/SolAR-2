// A world that flies into Uranus. It never turns, so its light and its shadows are painted on it. In the air of the planet it gets hot.
Shader "SolAR/Falling World"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map with its light (360 x 180 degrees)", 2D) = "grey" {}
        _Light("How bright it is", Range(0, 4)) = 1
        _Heat("How hot it is", Range(0, 1)) = 0
        _Ahead("Where it flies to, seen from this object", Vector) = (0, 0, 1, 0)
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
            #include "Painting.hlsl"
            #include "Fire.hlsl"

            half _Light;
            half _Heat;
            float3 _Ahead;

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
                float2 place = PlaceInPainting(input.place);
                float2 stepX = ddx(place), stepY = ddy(place);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                half3 map = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place, stepX, stepY).rgb;
                // Its front gets hot first
                half front = saturate(dot(normalize(input.place), _Ahead) * .6h + .55h);
                half heat = _Heat * front * (.75h + .5h * map.g);
                return half4(map * _Light + Fire(heat), 1);
            }
            ENDHLSL
        }
    }
}
