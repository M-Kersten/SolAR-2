// The sky above Gale crater: by day, in the blue evening, and everything in between.
Shader "SolAR/Gale Sky"
{
    Properties
    {
        [NoScaleOffset] _Day("Day (360 degrees)", 2D) = "grey" {}
        [NoScaleOffset] _Night("Evening (360 degrees)", 2D) = "grey" {}
    }

    SubShader
    {
        Tags { "RenderType" = "Background" "Queue" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Gale.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 direction : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.direction = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 color = GaleSky(input.direction, 0);
                // The haze on the ground also lies in front of the mountains. The land ends at a kilometre, and the picture goes on below the
                // horizon: there is nothing but haze there
                float3 way = normalize(input.direction);
                // Higher than this there is less than half a percent of it
                UNITY_BRANCH
                if (way.y < .15 && _Air.x > 1e-9)
                {
                    half haze = .60h * exp(-max(way.y, 0) * 34) + .38h * smoothstep(-.002, -.014, way.y);
                    color = lerp(color, AirColor(way.xz), haze);
                }

                // Without this, the glow around the Sun has stripes
                float2 pixel = input.positionCS.xy;
                half grain = frac(52.9829189 * frac(dot(pixel, float2(.06711056, .00583715)))) - .5h;
                return half4(color * (1 + grain * .035h), 1);
            }
            ENDHLSL
        }
    }
}
