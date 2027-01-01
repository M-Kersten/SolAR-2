// Loose lumps of ice in and just above the rings of Saturn. All of them are one mesh. They stream past with the ice, and whoever goes out of sight behind the
// player comes back ahead of them. Every lump knows its place in the ring, so it goes over the waves that a small moon makes.
Shader "SolAR/Ring Grains"
{
    Properties
    {
        [NoScaleOffset] _Lump("Lumps: 4 x 4 of them. Which way they face (RG), how deep a fold is (B), where there is ice (A)", 2D) = "white" {}
        _Edges("Where the two edges are, across the gap (metres)", Vector) = (6.5, 42.5, 0, 0)
        _Ice("Colour of the ice", Color) = (.95, .90, .80, 1)
        _Bright("Brightness in the sunlight", Float) = 1.25
        [HDR] _Fill("Light of the planet, in the shadows", Color) = (.095, .083, .062, 1)
        _Sun("To the Sun, seen from this object", Vector) = (-.93, .29, -.23, 0)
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
            #include "RingWaves.hlsl"
            #include "RingLump.hlsl"

            /// Set by RingWakeView: how far into the ring the player is, in metres
            float4 _WakeHere;

            /// How large a lump may be, in metres. Right in front of the player it only looks like a picture of a lump, and nothing large may fly through them
            float MostAt(float along, float aside)
            {
                return .025 + .075 * max(0, length(float2(along, aside)) - .5);
            }

            struct Attributes
            {
                /// Along the gap (0 to 1 of its layer), how far above the ring (in its own size), and how far into the ring (metres, or 0 to 1 of its layer)
                float4 positionOS : POSITION;
                /// The corner of the square, from -1 to 1
                float2 corner : TEXCOORD0;
                /// Which ring (X), how large (Y), its own number from 0 to 1 (Z), and how easily it flies up (W)
                float4 lump : TEXCOORD1;
                /// How long its layer is (X). When that goes along with the player across the ring too, how wide it is (Y), and otherwise 0. In metres
                float2 layer : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            LumpVaryings Vertex(Attributes input)
            {
                LumpVaryings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float number = input.lump.z;
                // The ice stays where it is, and the layer goes along with the player: at its ends lumps grow and shrink
                float part = frac(input.positionOS.x - _Wake.w / input.layer.x);
                float there = min(part, 1 - part) * 7;
                float depth = input.positionOS.z;
                if (input.layer.y > 0)
                {
                    float across = frac(depth - _WakeHere.x / input.layer.y);
                    there = min(there, min(across, 1 - across) * 6);
                    depth = _WakeHere.x + (across - .5) * input.layer.y;
                    there = min(there, depth * 8);
                }
                float loose;
                float3 middle = OnRing((part - .5) * input.layer.x, depth, input.lump.x, _Edges.xy, loose);
                float bob = sin(_Time.y * (.25 + .3 * number) + number * 40) * .02;
                float size = min(input.lump.y, MostAt(middle.x, input.lump.x > .5 ? 100 : depth - _WakeHere.x));
                middle += FaceOfRing(middle.x, depth, input.lump.x, _Edges.xy, middle) * (input.positionOS.y * size + bob);
                middle.y += loose * input.lump.w * .75;
                // What flies off the top goes over it, away from the gap
                middle.z -= loose * input.lump.w * .5;
                ShowLump(output, middle, input.corner, size * saturate(there), number, .35);
                return output;
            }
            ENDHLSL
        }
    }
}
