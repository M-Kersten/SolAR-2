// It gets dark around the planet that the player leaves for. This is a ball around their head, drawn over everything that is there: the other
// planets, the sun, the orbits and also the player's own room. Only the planet and the robot beside it stay in the light. DepartureView sets
// everything here.
Shader "SolAR/Trip Dusk"
{
    Properties
    {
        [HideInInspector] _Goal("Planet (in the world)", Vector) = (0, 0, 1, 0)
        [HideInInspector] _Reach("Cosine where it starts to get dark (X) and where it is darkest (Y), How dark that is (Z)", Vector) = (.9, .8, 0, 0)
        [HideInInspector] _Sun("Sun (in the world), its radius (W)", Vector) = (0, 0, 1, 0)
    }

    SubShader
    {
        // After everything that shines in space, and before the dust
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // It covers the room too, so alpha gets as much darker as the colors
            Blend One OneMinusSrcAlpha
            ZTest Always
            ZWrite Off
            Cull Front

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            float3 _Goal;
            half3 _Reach;
            float4 _Sun;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromEye : TEXCOORD0;
                nointerpolation float3 toGoal : TEXCOORD1;
                /// And the cosine of its edge, seen from the player
                nointerpolation float4 toSun : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(position);
                // Each eye has its own line to the planet, so the light hangs as far away as the planet does
                output.fromEye = position - GetCameraPositionWS();
                output.toGoal = normalize(_Goal - GetCameraPositionWS());
                float3 toSun = _Sun.xyz - GetCameraPositionWS();
                float away = length(toSun);
                output.toSun = float4(toSun / away, sqrt(1 - saturate(_Sun.w * _Sun.w / (away * away))));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 direction = normalize(input.fromEye);
                half dark = smoothstep(_Reach.x, _Reach.y, dot(direction, input.toGoal));
                // The sun is so bright that nobody would look at a planet next to it. Its glow is twice as wide as the sun itself
                float facingSun = 1 - dot(direction, input.toSun.xyz);
                float edge = 1 - input.toSun.w;
                dark = _Reach.z * max(dark, smoothstep(edge * 5, edge, facingSun));
                // A slow change to dark has few steps, and the eye sees each of them as a line
                dark += (InterleavedGradientNoise(input.positionCS.xy, 0) - .5h) * 3 / 255;
                return half4(0, 0, 0, saturate(dark));
            }
            ENDHLSL
        }
    }
}
