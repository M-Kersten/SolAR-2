// Icebergs of diamond, close to the deck. They are painted from the eyes of the player. What you see through a flat side lies deeper than that
// side, or in front of it, so every one of them moves a bit differently when you move your head.
Shader "SolAR/Diamond Bergs"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 x 90 degrees, with the horizon in the middle)", 2D) = "black" {}
        _Trembling("How much the light in them moves with the sea, in degrees", Range(0, 2)) = .35
        _Lamps("How bright the lanterns are in them", Range(0, 4)) = 1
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

            half _Trembling;
            half _Lamps;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// Two numbers for chance, the same for a whole flat side
                float2 chance : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 view : TEXCOORD1;
                nointerpolation float3 normal : TEXCOORD2;
                nointerpolation float2 chance : TEXCOORD3;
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
                output.chance = input.chance;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float3 view = normalize(input.view);
                float3 way = lerp(normalize(input.place), view, lerp(-.6, 1.8, input.chance.x));
                float2 tremble = sin(_Time.y * float2(.9, .7) * (.6 + input.chance.y) + input.chance * 40) + sin(_Time.y * float2(.37, .43) + input.chance.yx * 60);
                way.xy += tremble * (_Trembling * .00873);
                way = normalize(way);

                // The painting has more detail than the screen when a berg is far away
                float2 place = float2(atan2(way.x, way.z) * INV_TWO_PI + .5, asin(clamp(way.y, -1, 1)) * INV_PI * 2 + .5);
                float2 stepX = ddx(place), stepY = ddy(place);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                half3 color = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place, stepX, stepY).rgb;

                float3 back = reflect(view, normalize(input.normal));
                half glint = 0;
                for (int i = 0; i < 4; i++)
                    glint += pow(saturate(dot(back, normalize(LanternPlaces[i] - input.place))), 1500);
                return half4(color + LanternColor * (glint * 5 * _Lamps), 1);
            }
            ENDHLSL
        }
    }
}
