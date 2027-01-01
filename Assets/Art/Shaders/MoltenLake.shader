// The liquid part of a lake of lava. Plates of crust float on it (SolAR/Lava Crust), so between those you look into something that glows
// and streams.
Shader "SolAR/Molten Lake"
{
    Properties
    {
        [NoScaleOffset] _Lava("Cracks (R) Grain (G) Clouds (B)", 2D) = "grey" {}
        _Size("Metres In One Picture", Float) = 60
        _Middle("Middle Of The Lake In The Mesh (metres)", Vector) = (0, 0, 160, 0)
        _Flow("Where The Lake Goes (metres per second, X and Z)", Vector) = (-.4, 0, -.2, 0)
        _Round("Round (seconds)", Float) = 24
        _Glow("Light Up", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+1" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "MoltenLake.hlsl"

            TEXTURE2D(_Lava);
            SAMPLER(sampler_Lava);

            CBUFFER_START(UnityPerMaterial)
                float4 _Middle;
                float4 _Flow;
                float _Size;
                float _Round;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                float2 fromSpring : TEXCOORD1;
                float away : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(position);
                output.place = input.positionOS.xz / _Size;
                output.fromSpring = (input.positionOS.xz - _Middle.xz - Spring) / SpringReach;
                output.away = distance(position, BetweenTheEyes());
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Two copies stream along and take turns. Before one is too far, the other takes over
                float first = frac(_Time.y / _Round);
                float second = frac(first + .5);
                float2 way = _Flow.xz * _Round / _Size;
                half3 one = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place - way * (first - .5)).rgb;
                half3 two = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place * 1.13 + float2(.37, .61) - way * (second - .5)).rgb;
                half3 skin = lerp(one, two, abs(2 * first - 1));

                // Where lava comes up it is the hottest, and there it goes up and down slowly
                half spring = exp(-dot(input.fromSpring, input.fromSpring) * 1.6h);
                half heat = .74h + .75h * skin.r + .60h * (skin.b - .5h) - .30h * skin.g;
                heat += spring * (.42h + .16h * sin(_Time.y * .9)) + .35h * _LakePower + _Glow * .8h;
                return half4(ThroughHotAir(HeatColor(heat), input.away), 1);
            }
            ENDHLSL
        }
    }
}
