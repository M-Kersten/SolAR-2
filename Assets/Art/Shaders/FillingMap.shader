// The small map of the moon on the easel. One half of it is empty, until the player draws that half. Then it fills up from its middle, like wet paint.
Shader "SolAR/Filling Map"
{
    Properties
    {
        [NoScaleOffset] _Before("The map as it was", 2D) = "white" {}
        [NoScaleOffset] _After("The map when it is full", 2D) = "white" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Middle("Where it begins: X and Y from 0 to 1, how far that goes, and how wide the sheet is for its height", Vector) = (.7375, .5, .42, 1.6)
        _Filled("How full it is", Range(0, 1)) = 0
        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "PropLighting.hlsl"

            float4 _Middle;
            half _Filled;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            TEXTURE2D(_Before);
            SAMPLER(sampler_Before);
            TEXTURE2D(_After);
            SAMPLER(sampler_After);
            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3 normalWS : TEXCOORD2;
                float4 shadowPlace : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = input.uv;
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.shadowPlace = ShadowPlaceOn(output.positionWS, output.normalWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 paper = SAMPLE_TEXTURE2D(_Before, sampler_Before, input.uv).rgb;
                UNITY_BRANCH
                if (_Filled > 0)
                {
                    half3 full = SAMPLE_TEXTURE2D(_After, sampler_After, input.uv).rgb;
                    float2 from = (input.uv - _Middle.xy) * float2(_Middle.w, 1);
                    half away = length(from) + (SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.uv * 1.7).r - .5h) * .16h;
                    half front = _Filled * _Middle.z * 1.25h - away;
                    half rim = smoothstep(.045h, 0, abs(front)) * step(_Filled, .99h) * step(.5, input.uv.x);
                    paper = lerp(paper, full, smoothstep(0, .02h, front)) * lerp(1, half3(.45h, .68h, .78h), rim * .7h);
                }

                PropSurface surface;
                surface.albedo = paper;
                surface.normal = normalize(input.normalWS);
                surface.occlusion = 1;
                surface.roughness = .92h;
                surface.metal = 0;
                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = 0;
                return half4(PropShade(surface, input.positionWS, lamps, SunOn(input.shadowPlace)), 1);
            }
            ENDHLSL
        }
    }
}
