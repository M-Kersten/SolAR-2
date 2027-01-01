// The orbit of a planet in the room: a fine line that is bright behind the planet and fades on its way around, so it shows where
// the planet comes from. A corner of the mesh only says how far back along the orbit it is (X, from 0 to 1) and on which side of
// the line (Y). It only adds light, because the real room is behind it.
Shader "SolAR/Orbit Line"
{
    Properties
    {
        _Color("Color", Color) = (1, .93, .80, 1)
        _Head("Brightness Behind The Planet", Range(0, 1)) = .42
        _Tail("Brightness At The End", Range(0, 1)) = .06
        _Width("Width, In Pixels Of The Headset", Range(1, 6)) = 2.2
        [HideInInspector] _Shown("How Bright", Range(0, 3)) = 1
        [HideInInspector] _Drawn("How Much Of The Orbit There Is", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Head;
                half _Tail;
                half _Width;
                half _Shown;
                half _Drawn;
            CBUFFER_END

            /// In metres. An orbit goes past the hips of the player, and close by it would be a bright band
            static const float2 NearFade = float2(.35, .95);
            /// In metres. From close by it is no thinner than this
            static const float ThinnestLine = .0028;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half2 light : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float back = input.positionOS.x * _Drawn;
                float sine, cosine;
                sincos(back * TWO_PI, sine, cosine);
                float3 position = TransformObjectToWorld(float3(sine, 0, cosine));
                float3 along = TransformObjectToWorldDir(float3(cosine, 0, -sine));
                float3 toEye = GetCameraPositionWS() - position;
                float away = max(length(toEye), .01);
                float width = max(ThinnestLine, away * PixelSize * _Width);
                position += normalize(cross(along, toEye)) * (input.positionOS.y * width * .5);

                half left = 1 - input.positionOS.x;
                half light = lerp(_Tail, _Head, left * left) + _Head * .8h * exp(-input.positionOS.x * 26);
                // When it is not done yet, it ends in nothing
                light *= saturate((1 - input.positionOS.x) * 12 + _Drawn * 8 - 7);
                output.positionCS = TransformWorldToHClip(position);
                output.light = half2(light * _Shown * smoothstep(NearFade.x, NearFade.y, away), input.positionOS.y);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return half4(_Color.rgb * (input.light.x * (1 - abs(input.light.y))), 0);
            }
            ENDHLSL
        }
    }
}
