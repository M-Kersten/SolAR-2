// A dust devil: a twister of dust in the crater. It is so thin that the player can stand in one. Its shape is a round sheet, one metre high,
// that gets its form here: wide at the foot where it throws up the sand, then a waist, and wider again at the top. It leans with the wind, and
// its middle wanders. Two sheets in each other turn at their own speed, so there is something behind what you see.
Shader "SolAR/Dust Devil"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        [MainColor] _Color("Dust", Color) = (.72, .55, .42, 1)
        _Speed("Rounds a second", Float) = .24
        _Seed("Which one", Float) = 0
        _Thick("How much dust", Range(0, 1)) = .55
        _Glow("Light Up", Range(0, 1)) = 0
        [Toggle(_FOOT)] _IsFoot("The Sand It Throws Out At Its Foot", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-30" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #pragma shader_feature_local _FOOT
            #include "Gale.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Speed;
                float _Seed;
                half _Thick;
                half _Glow;
            CBUFFER_END

            #define ROUND 6.28319

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0; // around, and up
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half3 look : TEXCOORD1; // how much this side faces the player, how close it is, and how much sun it gets
                half4 air : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// How wide it is at a height, where 1 is the widest of the top. Y: how much wider it gets
            float2 Wide(float high)
            {
                #if defined(_FOOT)
                return float2(.30 + .95 * high * (2 - high), 1.9 * (1 - high));
                #else
                float foot = .30 * exp(-high * 20);
                return float2(.24 + .58 * high * sqrt(high) + foot, .87 * sqrt(high) - 20 * foot);
                #endif
            }

            /// Where its middle is, in metres. All sheets of one dust devil have the same middle at the same height
            float2 Middle(float metres)
            {
                float time = _Time.y;
                float2 sway = float2(sin(metres * .31 - time * .55) + .6 * sin(metres * .13 - time * .23), cos(metres * .27 - time * .46));
                return WindWay * (.028 * pow(max(metres, 0), 1.5)) + sway * (.030 * min(metres, 24));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float high = input.uv.y, turn = input.uv.x * ROUND;
                float2 out_ = float2(sin(turn), cos(turn));
                // It is not quite round, and that turns along
                float2 shape = Wide(high);
                float wide = shape.x * (1 + .10 * sin(turn * 2 - _Time.y * _Speed * 5 + high * 9) + .06 * sin(turn * 3 + high * 14 + _Seed * 9));
                float3 positionWS = TransformObjectToWorld(float3(out_.x * wide, high, out_.y * wide));
                float tall = length(float3(UNITY_MATRIX_M._m01, UNITY_MATRIX_M._m11, UNITY_MATRIX_M._m21));
                float metres = high * tall;
                positionWS.xz += Middle(metres);

                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = input.uv;
                float3 toEye = GetWorldSpaceNormalizeViewDir(positionWS);
                float slope = shape.y * length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20)) / max(tall, 1e-4);
                output.look.x = abs(dot(normalize(float3(out_.x, -slope, out_.y)), toEye));
                // Nothing passes right through the eyes of the player
                output.look.y = smoothstep(.25, 1.4, distance(positionWS, GetCameraPositionWS()));
                output.look.z = dot(out_, normalize(_MainLightPosition.xz)) * .5 + .5;
                output.air = AirBetween(positionWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float high = input.uv.y;
                float turned = input.uv.x + _Time.y * _Speed;
                // Whole numbers around, or there would be a seam. The dust goes up in long threads, that wind around it
                half threads = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(turned * 2 + high * 1.6, high * .55 - _Time.y * .06 + _Seed)).r;
                half clouds = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(turned + high * .5, high * .30 - _Time.y * .045 + _Seed * 1.7)).r;
                half noise = threads * .45h + clouds * .55h;
                #if defined(_FOOT)
                // It is thrown out and falls back
                half soft = smoothstep(1, .05, high) * smoothstep(0, .25, high);
                half dust = smoothstep(.36, .74, noise);
                #else
                half soft = smoothstep(1, .30, high) * (.55h + .45h * exp(-high * 5)) * smoothstep(0, .02, high);
                half dust = smoothstep(.33, .72, noise);
                #endif
                // At its sides you look along the sheet, and there it fades
                half alpha = dust * soft * pow(saturate(input.look.x), 1.4h) * input.look.y * _Thick;
                half3 color = Dusk(_Color.rgb * (.52h + .62h * input.look.z) * (.80h + .42h * threads + _Glow));
                return half4(color * input.air.a + input.air.rgb, alpha);
            }
            ENDHLSL
        }
    }
}
