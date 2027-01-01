// The stones between Mars and Jupiter that never became a planet. All of them are one mesh, and here each one goes around the
// sun, the inner ones faster, and tumbles. Real stones: they are solid, so they hide the room behind them.
Shader "SolAR/Asteroid Belt"
{
    Properties
    {
        _Color("Stone", Color) = (.68, .63, .58, 1)
        _Light("Brightness", Range(0, 3)) = 1.3
        _Speed("Turns, In Degrees Per Second", Float) = .7
        [HideInInspector] _Shown("How Much Of It Is There", Range(0, 1)) = 1
        [HideInInspector] _Clear("Something To Read (XYZ), And How Wide It Is", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Clear;
                half4 _Color;
                half _Light;
                float _Speed;
                half _Shown;
            CBUFFER_END

            /// In metres from the sun, where a stone goes around at the speed of the material
            static const float Middle = 2.74;
            /// In metres. A stone never floats in front of the eyes of the player
            static const float2 NearFade = float2(.30, .55);
            /// The radius of the smallest and the largest stone, in metres. Nearly all of them are small
            static const float2 Sizes = float2(.0024, .0095);
            /// A stone is always at least so many pixels from its middle to its edge, or it would flicker
            static const float FewestPixels = .75;

            struct Attributes
            {
                /// Around the middle of the stone, where 1 is about its radius
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// How far around the sun in radians, how far away, how high, and a number of its own from 0 to 1
                float4 stone : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Tumble(float3 place, float seed)
            {
                float sine, cosine;
                float3 axis = normalize(frac(seed * float3(17.3, 31.7, 57.1)) - .5 + float3(0, .01, 0));
                sincos(seed * 40 + _Time.y * (.15 + .5 * frac(seed * 91.7)), sine, cosine);
                return place * cosine + cross(axis, place) * sine + axis * dot(axis, place) * (1 - cosine);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                // The same direction as the planets
                float angle = input.stone.x - radians(_Time.y * _Speed) * pow(abs(input.stone.y / Middle), -1.5);
                float seed = input.stone.w;
                float3 middle = TransformObjectToWorld(float3(sin(angle) * input.stone.y, input.stone.z, cos(angle) * input.stone.y));
                float3 eyes = BetweenTheEyes();
                float3 toStone = middle - eyes;
                float away = length(toStone);

                float size = smoothstep(seed * .7, seed * .7 + .3, _Shown) * smoothstep(NearFade.x, NearFade.y, away);
                // Nothing floats between the eyes and something to read
                float3 toText = _Clear.xyz - eyes;
                float text = max(length(toText), .01);
                float beside = length(cross(toStone, toText)) / max(away, .01);
                size *= _Clear.w <= 0 || dot(toStone, toText) < 0 || away > text + .15 ? 1 : smoothstep(_Clear.w, _Clear.w * 1.3, beside);

                size *= max(lerp(Sizes.x, Sizes.y, pow(seed, 8)) * length(mul((float3x3)UNITY_MATRIX_M, float3(1, 0, 0))), away * PixelSize * FewestPixels);
                float3 normal = Tumble(input.normalOS, seed);
                output.positionCS = TransformWorldToHClip(middle + Tumble(input.positionOS.xyz, seed) * size);

                half facing = saturate(dot(normal, DirectionToSun(middle)));
                half shade = .55h + .75h * frac(seed * 13.7);
                output.color = _Color.rgb * shade * (facing * _Light + .10h + .06h * normal.y) * half3(1, .95h, .88h);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return half4(input.color, 1);
            }
            ENDHLSL
        }
    }
}
