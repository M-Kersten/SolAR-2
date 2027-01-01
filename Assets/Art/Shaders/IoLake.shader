// The lake of lava on Io. A black crust floats on it in plates, that drift and tear, with fire in the seams. Along the shore the crust breaks
// against the rocks, so there is a hot ring: the spacecraft Juno saw those in 2024. There is no air, so nothing gets paler far away.
// The painting knows where you can see the lake, so that says where its edge is.
Shader "SolAR/Io Lake"
{
    Properties
    {
        [NoScaleOffset] _Lava("Cracks (R) Grain (G) Clouds (B)", 2D) = "grey" {}
        [NoScaleOffset] _Seen("Where you see the lake in the painting (R)", 2D) = "white" {}
        _Part("Where that is in the painting of 360 degrees (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _Size("Metres In One Picture", Float) = 46
        _Flow("Where The Crust Goes (metres per second, X and Z)", Vector) = (-.35, 0, -.5, 0)
        _Round("Round (seconds)", Float) = 26
        _Power("How much Jupiter squeezes", Range(0, 1)) = 0
        _Glow("Pointed At", Range(0, 1)) = 0
    }

    SubShader
    {
        // After the painted sky and its rim, because a part of the lake is so far away that it is painted on the sky
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-105" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"
            #include "MoltenLake.hlsl"

            TEXTURE2D(_Lava);
            SAMPLER(sampler_Lava);
            TEXTURE2D(_Seen);
            SAMPLER(sampler_Seen);

            CBUFFER_START(UnityPerMaterial)
                float4 _Part;
                float4 _Flow;
                float _Size;
                float _Round;
                half _Power;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Its place on the lake in metres. The mesh itself is closer, so that it is in front of the painted ground
                float2 lake : TEXCOORD0;
                /// How far it is from the shore, in metres
                float shore : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                float3 lake : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = input.positionOS.xyz;
                output.lake = float3(input.lake, input.shore);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = input.lake.xy / _Size;
                // Two copies of the crust drift along and take turns. Before one is too far, the other takes over
                float first = frac(_Time.y / _Round);
                float second = frac(first + .5);
                float2 way = _Flow.xz * _Round / _Size;
                half3 one = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, place - way * (first - .5)).rgb;
                half3 two = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, place * 1.13 + float2(.37, .61) - way * (second - .5)).rgb;
                half3 skin = lerp(one, two, abs(2 * first - 1));
                // Much bigger plates, so that it doesn't look the same everywhere
                half3 wide = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, place * .19 + float2(.11, .53) + _Time.y * float2(.0006, -.0009)).rgb;

                half beat = .5h + .5h * sin(_Time.y * .7 + wide.b * 9);
                half seams = skin.r * (.62h + 1.1h * wide.b) + wide.r * wide.r * .75h;
                float ragged = input.lake.z + (skin.g - .5) * 2.4 + (wide.b - .5) * 5;
                half ring = exp(-max(ragged - .4, 0) * .55) * (.80h + .20h * beat);
                half heat = seams * (.92h + .85h * _Power) + ring * 1.35h + .30h * skin.b * skin.b - .16h * skin.g;
                heat += _Power * (.24h + .30h * smoothstep(.45h, .8h, wide.b)) + _Glow * .5h;

                half3 crust = lerp(half3(.017h, .013h, .012h), half3(.066h, .048h, .036h), skin.g) * (.75h + .6h * wide.b);
                half3 color = crust * (1 - saturate(heat * .8h)) + HeatColor(heat) * (1 + .35h * _Power);
                half seen = SAMPLE_TEXTURE2D(_Seen, sampler_Seen, (PlaceInPainting(input.fromPainter) - _Part.xy) / _Part.zw).r;
                return half4(color, seen);
            }
            ENDHLSL
        }
    }
}
