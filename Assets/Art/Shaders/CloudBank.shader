// The bank of clouds that the lookout deck sails through: a ball around the deck with five layers of cloud in it, each further
// away. Everything on the deck is inside the ball, so it stays visible.
Shader "SolAR/Cloud Bank"
{
    Properties
    {
        [NoScaleOffset] _Noise("Lumps", 3D) = "grey" {}
        _LumpSize("Size of the picture (metres)", Float) = 9
        [HideInInspector] _Light("Light side", Color) = (1, 1, 1, 1)
        [HideInInspector] _Shade("Dark side", Color) = (.5, .5, .5, 1)
        [HideInInspector] _Cover("Closed", Range(0, 1)) = 0
        [HideInInspector] _First("Where it closes first", Vector) = (0, 0, 1, 0)
        [HideInInspector] _Travelled("Travelled (metres)", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            // The player is inside the ball
            Cull Front

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            #define LAYERS 5
            static const float Distances[LAYERS] = { 3.1, 4, 5.3, 7.2, 10 };
            // The near layers never close completely, or the player would only see the first one
            static const half Thickest[LAYERS] = { .34, .42, .55, .75, 1 };

            TEXTURE3D(_Noise);
            SAMPLER(sampler_Noise);
            float _LumpSize;
            half3 _Light;
            half3 _Shade;
            half _Cover;
            float3 _First;
            float3 _Travelled;
            /// Set by ThunderstormView and MovingShadowView
            half4 _PassingLight;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float3 fromMiddle = GetCameraPositionWS() - TransformObjectToWorld(float3(0, 0, 0));
                float3 direction = normalize(input.positionWS - GetCameraPositionWS());
                float along = dot(fromMiddle, direction);
                float outside = dot(fromMiddle, fromMiddle) - along * along;

                // One side closes half a turn before the other
                half cover = saturate(_Cover * 1.6h - .6h * (.5h - .5h * dot(direction, _First)));
                half thinnest = lerp(1, -.5h, cover);

                half3 color = 0;
                half through = 1;
                for (int i = 0; i < LAYERS; i++)
                {
                    float3 place = fromMiddle + direction * (sqrt(Distances[i] * Distances[i] - outside) - along);
                    half lump = SAMPLE_TEXTURE3D(_Noise, sampler_Noise, (place + _Travelled) / _LumpSize).r;
                    half thickness = smoothstep(thinnest, thinnest + .5h, lump) * Thickest[i];
                    half light = saturate(lump * 1.5h - .3h + direction.y * .35h);
                    color += lerp(_Shade, _Light, light) * (thickness * through);
                    through *= 1 - thickness;
                }

                color *= 1 + 5 * _PassingLight.rgb;
                return half4(color, 1 - through);
            }
            ENDHLSL
        }
    }
}
