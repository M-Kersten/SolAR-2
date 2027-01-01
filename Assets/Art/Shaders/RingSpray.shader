// Ice that a surfboard or a hand throws up out of a ring of Saturn: some lumps and lots of tiny grains. Without air nothing hangs around like smoke, so every
// grain flies by itself. The object is where it comes from, with the same axes as the ring. A script only says how much there is and which way it flies.
Shader "SolAR/Ring Spray"
{
    Properties
    {
        [NoScaleOffset] _Lump("Lumps: 4 x 4 of them. Which way they face (RG), how deep a fold is (B), where there is ice (A)", 2D) = "white" {}
        [HideInInspector] _Edges("Not used here", Vector) = (0, 0, 0, 0)
        _Ice("Colour of the ice. Fresh from inside it is whiter than the ring", Color) = (1, 1, 1, 1)
        _Bright("Brightness in the sunlight", Float) = 1.5
        [HDR] _Fill("Light of the planet, in the shadows", Color) = (.095, .083, .062, 1)
        _Sun("To the Sun, seen from this object", Vector) = (-.93, .29, -.23, 0)
        [HideInInspector] _Spray("How much (X, 0 to 1), how large (Y), how fast the ice streams by (Z, metres per second), and how quickly the ring takes it along (W, per second)", Vector) = (0, 1, 0, 2.4)
        [HideInInspector] _Way("Which way it flies, in metres per second. And over how many metres it starts, along the gap (W)", Vector) = (0, 1, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "TransparentCutout" "Queue" = "AlphaTest" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB
            Cull Off
            AlphaToMask On

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment LumpFragment
            #include "RingLump.hlsl"

            // Set for every fountain apart, so not in the material
            /// How much (X, 0 to 1), how large (Y), how fast the ice streams by (Z, metres per second), and how quickly the ring takes it along (W, per second)
            float4 _Spray;
            /// Which way it flies, in metres per second, and over how many metres it starts, along the gap (W)
            float4 _Way;

            /// The rings pull it back, slowly. In metres per second squared
            static const float Pull = 1.9;
            /// How much the way of one grain differs from that of the others, as a part of the speed
            static const float Spread = .36;

            struct Attributes
            {
                /// How its way differs from that of the others: along, up and across, from -1 to 1
                float4 positionOS : POSITION;
                /// The corner of the square, from -1 to 1
                float2 corner : TEXCOORD0;
                /// How large it is (X), its own number from 0 to 1 (Y), how long it flies in seconds (Z), and when it starts (W, 0 to 1)
                float4 lump : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            LumpVaryings Vertex(Attributes input)
            {
                LumpVaryings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float number = input.lump.y;
                float passed = frac(_Time.y / input.lump.z + input.lump.w);
                float age = passed * input.lump.z;
                float3 place = (_Way.xyz + input.positionOS.xyz * length(_Way.xyz) * Spread) * age;
                place.x += (frac(number * 37) - .5) * _Way.w;
                // It leaves with the speed of the board, and the ring slowly takes it along
                float drag = max(_Spray.w, .01);
                place.x -= _Spray.z * (age - (1 - exp(-age * drag)) / drag);
                place.y -= .5 * Pull * age * age;
                // The first ones fly, too, when there is only a little. It grows out of the ice, and is gone at the end
                float there = saturate((_Spray.x - input.lump.w * .97) * 6) * saturate(passed * 14) * saturate((1 - passed) * 3);
                ShowLump(output, place, input.corner, input.lump.x * _Spray.y * there, number, 5);
                return output;
            }
            ENDHLSL
        }
    }
}
