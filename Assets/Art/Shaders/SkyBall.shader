// A planet or a moon in space, as a real ball: when it moves, its shadow side stays turned away from the Sun. The Sun is where it is in the painting:
// the light on the deck comes from a slightly different side, or things there get too dark.
// The object has its poles above and below, and the map has its south pole at the bottom. It has the same size in all directions.
Shader "SolAR/Sky Ball"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map (360 x 180 degrees)", 2D) = "grey" {}
        _Light("How bright it is", Range(0, 4)) = 1.12
        _Spin("Rounds in a minute", Float) = 0
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        [Header(Air)]
        _Air("How much darker the edge is, because you look through more air", Range(0, 1)) = 0
        _AirColor("Color of the air at the edge", Color) = (0, 0, 0, 1)
        _Glow("Pointed At", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            half _Light;
            float _Spin;
            float3 _Sun;
            half _Air;
            half3 _AirColor;
            half _Glow;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 view : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.positionOS.xyz;
                output.view = TransformWorldToObject(GetCameraPositionWS()) - input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = PlaceInPainting(input.place);
                // Where the two ends of the map meet, the place jumps a whole round. Without that the ball gets a dotted line there
                float2 stepX = ddx(place), stepY = ddy(place);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                place.x -= frac(_Time.y * _Spin / 60);
                half3 map = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place, stepX, stepY).rgb;
                half3 normal = normalize(input.place);
                half toSun = dot(normal, _Sun);
                half toEyes = saturate(dot(normal, normalize(input.view)));
                half light = pow(saturate(toSun), .85h) * _Light * lerp(1, .36h + .64h * pow(toEyes, .55h), _Air);
                half edge = 1 - toEyes;
                edge *= edge;
                half3 color = lerp(map * light, _AirColor * saturate(toSun + .1h), .4h * _Air * edge * edge);
                // Also the side in the night, or a thin crescent would not show it
                color += map * (_Glow * .8h);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
