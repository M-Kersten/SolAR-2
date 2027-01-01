// The top of the wave in a ring of Saturn, where it curls over the player like the tunnel of a real surf wave: thousands of lumps of ice on their way from the
// highest line of the wave, over the head of the player, to the other side. They stream along with the ice too. See RingWaves.hlsl for where the tunnel is.
Shader "SolAR/Ring Tunnel"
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

            struct Attributes
            {
                /// Along the tunnel and along the arch (0 to 1), and how far outside the arch (metres)
                float4 positionOS : POSITION;
                /// The corner of the square, from -1 to 1
                float2 corner : TEXCOORD0;
                /// How large it is (X), and its own number from 0 to 1 (Y)
                float2 lump : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            LumpVaryings Vertex(Attributes input)
            {
                LumpVaryings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                const float tunnel = TunnelEnd - TunnelStart;
                float middle = MiddleOfTunnel();
                // StreamLength is not a whole number of tunnels, but nobody sees the lumps when it starts again
                float part = frac(input.positionOS.x - (_Wake.w + middle) / tunnel);
                float along = middle + (part - .5) * tunnel;
                float over = frac(input.positionOS.y + _Time.y * ArchSpeed);
                // At both ends of the tunnel, and while it grows, the arch doesn't get to the other side yet
                float there = saturate((CurlAt(_Wake.x - along) * 1.12 - over) * 9) * saturate(over * 12);
                float3 place = OnArch(along, over, input.positionOS.z, _Edges.x);
                // What comes down spreads out
                place.z -= over * over * over * input.positionOS.z * 1.5;
                ShowLump(output, place, input.corner, input.lump.x * there, input.lump.y, 1.6);
                return output;
            }
            ENDHLSL
        }
    }
}
