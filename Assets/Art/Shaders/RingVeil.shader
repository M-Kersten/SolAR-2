// The fine ice between the lumps of the tunnel of ice in a ring of Saturn. The Sun shines through it, and then ice is a little blue. Without this veil the
// player only sees loose lumps against a black sky.
// A corner of the mesh only knows where it is: X along the tunnel and Y over the arch, both from 0 to 1.
Shader "SolAR/Ring Veil"
{
    Properties
    {
        [NoScaleOffset] _Grain("Fine grain", 2D) = "grey" {}
        _Edges("Where the two edges are, across the gap (metres)", Vector) = (6.5, 42.5, 0, 0)
        _Sun("To the Sun, seen from this object", Vector) = (-.93, .29, -.23, 0)
        _Lit("Ice that the Sun shines on", Color) = (.80, .78, .72, 1)
        _Through("Ice that the Sun shines through", Color) = (.40, .56, .66, 1)
        _Thick("How thick it is, from 0 to 1", Range(0, 1)) = .9
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-94" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RingWaves.hlsl"

            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);

            CBUFFER_START(UnityPerMaterial)
                float4 _Edges;
                float4 _Sun;
                half4 _Lit;
                half4 _Through;
                half _Thick;
            CBUFFER_END

            /// Behind the lumps, in metres. Those would shine through it
            static const float Behind = .42;
            /// Longer than the tunnel, because it ends in shreds
            static const float Longer = 1.06;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// Along the ice (metres), over the arch (0 to 1), and how far the arch gets here
                float3 place : TEXCOORD0;
                /// How much sun falls on it (X) and through it (Y)
                half2 sun : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float along = MiddleOfTunnel() + (input.positionOS.x - .5) * (TunnelEnd - TunnelStart) * Longer;
                float over = input.positionOS.y;
                float curl = CurlAt(_Wake.x - along);
                // Without a tunnel all of it is one point, so it costs nothing
                float3 place = OnArch(along, over, Behind, _Edges.x) * step(.01, _Wake.z);
                output.positionCS = TransformObjectToHClip(place);
                output.place = float3(along + _Wake.w, over, curl);
                // The side that the player sees
                float3 inside = normalize(OnArch(along, over, 0, _Edges.x) - OnArch(along, over, 1, _Edges.x));
                half facing = dot(inside, _Sun.xyz);
                output.sun = half2(max(facing, 0), max(-facing, 0));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                // It streams along with the ice, and goes over the player
                float over = input.place.y - _Time.y * ArchSpeed;
                half wide = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, float2(input.place.x * .02, over * 1.4)).r;
                half fine = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, float2(input.place.x * .11, over * 5) + .3).r;
                half ice = wide * .55h + fine * .45h;
                // Shreds where the arch ends: further over while it grows, and at both ends of the tunnel
                half end = input.place.z * 1.1h - input.place.y;
                half there = saturate((end + (ice - .5h) * .5h) * 5.0h) * saturate(input.place.y * 9);
                half3 color = (_Lit.rgb * (.10h + .95h * input.sun.x) + _Through.rgb * (.16h + 1.05h * input.sun.y)) * (.45h + 1.1h * ice);
                return half4(color, there * _Thick * saturate(.35h + 1.3h * ice));
            }
            ENDHLSL
        }
    }
}
