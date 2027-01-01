// Makes the rivers of lava on a painted volcano flow. A narrow strip lies over each river, and the painted lava under it gets brighter in waves
// that come down the slope. The haze around the river lights up a little with them.
Shader "SolAR/Lava River"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [HDR] _Hot("Color Of A Wave", Color) = (1, .50, .14, 1)
        _Strength("How Much Brighter", Range(0, 2)) = .9
        _Lumps("Waves For Each Degree", Float) = 2.2
        _Speed("Speed (degrees per second)", Float) = .1
        [HDR] _Haze("Light In The Haze", Color) = (.16, .045, .008, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Hot;
                half4 _Haze;
                float _Strength;
                float _Lumps;
                float _Speed;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// How far down the river, in degrees, and from side to side: -1 to 1
                float2 river : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                float2 river : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                output.river = input.river;
                return output;
            }

            /// Lumps of hot lava, one after the other and never quite the same: 0 to 1
            half Wave(float along)
            {
                float a = sin(along * TWO_PI), b = sin(along * TWO_PI * .618 + 1.7), c = sin(along * TWO_PI * .271 + 4.1);
                return smoothstep(-.35, 1.5, a * .8 + b * .6 + c * .5);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 painted = SamplePainting(input.fromPainter);
                // Lava is the only thing there that is so bright and has so little blue
                half lava = smoothstep(.62h, .95h, painted.r) * saturate((painted.r - 1.6h * painted.b - .25h) * 5);
                half wave = Wave((input.river.x - _Time.y * _Speed) * _Lumps);
                half beside = 1 - abs(input.river.y);
                half3 light = _Hot.rgb * (lava * wave * _Strength) + _Haze.rgb * (beside * beside * (.45h + .55h * wave));
                return half4(light, 1);
            }
            ENDHLSL
        }
    }
}
