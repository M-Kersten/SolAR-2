// Strips of old cloth that are tied to the deck and blow in the wind, with the loop around the post and its knot. All of them are one mesh, and
// the wind blows along the Z axis of the object. Every corner knows where its strip is tied, so the cloth stays in place there and waves more
// and more towards its end.
Shader "SolAR/Streamer"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Color("Color", Color) = (.58, .33, .27, 1)
        _EndColor("Color at the end, bleached by the sun", Color) = (.70, .52, .43, 1)
        _StripeColor("Color of the two stripes", Color) = (.76, .70, .59, 1)
        _Length("Length (metres)", Float) = .46
        _Wave("Height of the waves (metres)", Float) = .045
        _Speed("Waves in a second", Float) = 1.3
        _Droop("How far the end hangs down (metres)", Float) = .10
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
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);
            half3 _Color;
            half3 _EndColor;
            half3 _StripeColor;
            float _Length;
            float _Wave;
            float _Speed;
            float _Droop;

            struct Attributes
            {
                /// Where the strip is tied, or the place itself of a corner of a loop or a knot
                float4 positionOS : POSITION;
                /// Of a loop or a knot. A strip has none: it follows from the waves
                float3 normalOS : NORMAL;
                /// Part of the length (X), half its width with a sign for the side (Y), where it is in its wave (Z), its own length (W)
                float4 cloth : TEXCOORD0;
                /// Metres along the cloth, and from one hem (-1) to the other (1)
                float2 weave : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 normalWS : TEXCOORD0;
                half along : TEXCOORD1;
                float2 weave : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// How far to the side the cloth is. Two waves that never fit, or it looks like a machine
            float Side(float along, float start)
            {
                float time = _Time.y * _Speed * TWO_PI;
                return _Wave * along * (sin(along * 7.5 - time + start) + .45 * sin(along * 12.3 - time * 1.37 + start * 2.1));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float along = input.cloth.x;
                float size = _Length * input.cloth.w;
                float side = Side(along, input.cloth.z);
                float gust = .75 + .25 * sin(_Time.y * .9 + input.cloth.z);
                float3 position = input.positionOS.xyz;
                position += float3(side, input.cloth.y - _Droop * along * along * (1.6 - gust) - .25 * side, along * size);
                output.positionCS = TransformObjectToHClip(position);

                float slope = (Side(along + .02, input.cloth.z) - Side(max(along - .02, 0), input.cloth.z)) / (.04 * size);
                bool isTied = dot(input.normalOS, input.normalOS) > .5;
                output.normalWS = TransformObjectToWorldNormal(isTied ? input.normalOS : normalize(float3(1, .25, -slope)));
                output.along = along;
                output.weave = input.weave;
                return output;
            }

            half4 Fragment(Varyings input, FRONT_FACE_TYPE isFront : FRONT_FACE_SEMANTIC) : SV_Target
            {
                half across = abs(input.weave.y);
                // Threads run along it, so the spots of dirt and wear are long and narrow
                half3 worn = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.weave * float2(1.7, .11)).rgb;
                half3 threads = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.weave * float2(6, .9)).rgb;

                half3 color = lerp(_Color, _EndColor, saturate(input.along * input.along + (worn.r - .5h) * .9h));
                half stripe = smoothstep(.36h, .42h, across) * smoothstep(.68h, .62h, across);
                color = lerp(color, _StripeColor, stripe * saturate(.55h + worn.g * .7h));
                // The hem is folded over and sewn: thicker, so it is darker, with dirt in it
                color *= 1 - .34h * smoothstep(.80h, .86h, across);
                color *= .72h + .56h * threads.b;

                half3 normal = normalize(input.normalWS) * IS_FRONT_VFACE(isFront, 1, -1);
                normal = normalize(normal + half3(0, (threads.g - .5h) * .5h, 0));
                half toSun = dot(normal, _MainLightPosition.xyz);
                // Light also shines through thin cloth, but not through a hem
                half light = saturate(toSun) + (.35h - .2h * smoothstep(.80h, .86h, across)) * saturate(-toSun);
                return half4(color * (.22h + .85h * light * _MainLightColor.rgb), 1);
            }
            ENDHLSL
        }
    }
}
