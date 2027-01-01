// Black dust on the white ice of Iapetus. It only takes light away from the painted ground, so the bumps in the painting stay to be seen. Where the ice is gone the
// ground lies a bit lower, and the edge throws a shadow on it.
Shader "SolAR/Warm Spot"
{
    Properties
    {
        [NoScaleOffset] _Spot("Where it is black", 2D) = "black" {}
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        _Dust("The light that the dust gives back", Color) = (.27, .20, .175, 1)
        _Sun("Way To The Sun", Vector) = (.81, .42, -.41, 0)
        _Edge("How far the shadow of the edge falls, as a part of the picture", Range(0, .1)) = .022
        _Tiles("How often the noise repeats", Float) = 2.3
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-90" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend DstColor Zero
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            TEXTURE2D(_Spot);
            SAMPLER(sampler_Spot);
            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Dust;
                float4 _Sun;
                float _Edge;
                float _Tiles;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                // The shape of the painted ground is coarse. A bit closer to the eyes it stays in front of that, and it looks the same
                float3 eyes = BetweenTheEyes();
                output.positionCS = TransformWorldToHClip(eyes + (TransformObjectToWorld(input.positionOS.xyz) - eyes) * .985);
                output.uv = input.uv;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half2 wide = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.uv * _Tiles).bg;
                half2 fine = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.uv * _Tiles * 3.7 + .37).bg;
                half rough = (wide.x - .5h) * .30h + (fine.x - .5h) * .24h;
                half here = SAMPLE_TEXTURE2D(_Spot, sampler_Spot, input.uv).r;
                half cover = smoothstep(.40h, .54h, here + rough * step(.02h, here));
                half toSun = SAMPLE_TEXTURE2D(_Spot, sampler_Spot, input.uv + normalize(_Sun.xz) * _Edge).r;
                half shadow = cover * (1 - smoothstep(.40h, .56h, toSun + rough));
                half3 dust = _Dust.rgb * (.72h + .62h * fine.y) * (1 - .62h * shadow);
                // Close to the edge the ice is thinner, and a bit of the dust shows through
                half thin = 1 - .10h * smoothstep(.05h, .40h, here);
                return half4(lerp(thin.xxx, dust, cover), 1);
            }
            ENDHLSL
        }
    }
}
