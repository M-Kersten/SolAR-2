// Smoke, powder or loose tufts of cloud: a few soft pictures that go their way, grow, and dissolve. They turn to the player.
// All of them are one mesh, and everything happens per corner.
Shader "SolAR/Rising Smoke"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Four wisps", 2D) = "white" {}
        _Color("Color", Color) = (.3, .2, .15, 1)
        _Below("Color From Below, When They Start", Color) = (.9, .3, .06, 1)
        _NearFade("Gone at / whole from (metres)", Vector) = (1.6, 3.4, 0, 0)
        _Strength("How Thick", Range(0, 1)) = .5
        _Hurry("How Fast", Float) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-5" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "MoltenLake.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _Below;
                float4 _NearFade;
                half _Strength;
                float _Hurry;
            CBUFFER_END

            struct Attributes
            {
                /// Where it starts
                float4 positionOS : POSITION;
                /// The corner, how long it takes (seconds), and when it starts (0 to 1)
                float4 corner : TEXCOORD0;
                /// The way that it goes, in metres, and which of the four pictures
                float4 way : TEXCOORD1;
                /// How wide at the start and at the end, how high for its width, and how thick
                float4 size : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half4 color : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float life = frac(_Time.y * _Hurry / input.corner.z + input.corner.w);
                float3 middle = TransformObjectToWorld(input.positionOS.xyz + input.way.xyz * life);
                float3 toPlayer = BetweenTheEyes() - middle;
                float away = length(toPlayer);
                float3 view = toPlayer / max(away, .01);
                float3 right = normalize(cross(float3(0, 1, 0), view) + float3(1e-4, 0, 0));
                float3 up = cross(view, right);
                // It rolls slowly while it goes
                float roll = (input.corner.w - .5) * 1.2 + (life - .5) * (input.way.w - 1.5) * .35;
                float2 corner = float2(input.corner.x * cos(roll) - input.corner.y * sin(roll), input.corner.x * sin(roll) + input.corner.y * cos(roll));
                float wide = lerp(input.size.x, input.size.y, life);
                output.positionCS = TransformWorldToHClip(middle + (right * corner.x + up * corner.y * input.size.z) * wide * .5);

                output.uv = (input.corner.xy * .5 + .5 + float2(fmod(input.way.w, 2), floor(input.way.w / 2))) * .5;
                half seen = smoothstep(0, .22, life) * smoothstep(1, .55, life) * smoothstep(_NearFade.x, _NearFade.y, away);
                // The lower side gets the light of the lava, most of all when it is still close to that
                half lit = saturate(.55h - input.corner.y * .45h) * saturate(1.1h - life * 1.5h) * (1 + _LakePower);
                output.color = half4(lerp(_Color.rgb, _Below.rgb, saturate(lit)), _Strength * input.size.w * seen);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half4 wisp = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                return half4(input.color.rgb * wisp.rgb, wisp.a * input.color.a);
            }
            ENDHLSL
        }
    }
}
