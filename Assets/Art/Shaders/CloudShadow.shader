// What a lamp sees of the player and of the robot, as white on black: see CloudShadowView. GiantSky.shader throws it on the clouds.
Shader "Hidden/SolAR/Cloud Shadow"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off
        ZTest Always
        // The darkest part wins. Together two soft edges would be darker, and then every knee and elbow is a ball
        BlendOp Max
        Blend One One

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        /// From the world to the lamp, that looks along Z
        float4x4 _GiantToLamp;
        /// How far it looks to each side, at a metre from it
        float _GiantWide;

        float4 OnPicture(float2 place, float depth)
        {
            #if UNITY_UV_STARTS_AT_TOP
            place.y = -place.y;
            #endif
            return float4(place / _GiantWide * depth, .5 * depth, depth);
        }
        ENDHLSL

        // Arms, legs and fingers. Each of them is as thick as its radius around the line between two places
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment

            // The same number as in CloudShadowView
            #define MOST_PARTS 80
            /// Both ends in the world, and how thick it is there (W)
            float4 _GiantFrom[MOST_PARTS];
            float4 _GiantTo[MOST_PARTS];
            /// A larger lamp gives softer shadows of what is close to it. In metres
            float _GiantLampSize;

            struct Attributes
            {
                /// The corner, from -1 to 1 (XY), and which part it is (Z)
                float3 positionOS : POSITION;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                nointerpolation float4 ends : TEXCOORD1;
                /// How thick at both ends (XY), and how soft (ZW)
                nointerpolation float4 edges : TEXCOORD2;
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output = (Varyings)0;
                int part = (int)(input.positionOS.z + .5);
                float3 from = mul(_GiantToLamp, float4(_GiantFrom[part].xyz, 1)).xyz;
                float3 to = mul(_GiantToLamp, float4(_GiantTo[part].xyz, 1)).xyz;
                // Beside or behind the lamp there is no shadow
                if (_GiantFrom[part].w <= 0 || min(from.z, to.z) < .08)
                    return output;

                output.ends = float4(from.xy / from.z, to.xy / to.z);
                output.edges = float4(_GiantFrom[part].w / from.z, _GiantTo[part].w / to.z, _GiantLampSize / from.z, _GiantLampSize / to.z);
                float2 way = output.ends.zw - output.ends.xy;
                float size = length(way);
                float2 along = size > 1e-4 ? way / size : float2(1, 0);
                float around = max(output.edges.x + output.edges.z, output.edges.y + output.edges.w);
                output.place = (output.ends.xy + output.ends.zw) * .5 + along * (input.positionOS.x * (size * .5 + around)) + float2(-along.y, along.x) * (input.positionOS.y * around);
                output.positionCS = OnPicture(output.place, 1);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 way = input.ends.zw - input.ends.xy;
                float part = saturate(dot(input.place - input.ends.xy, way) / max(dot(way, way), 1e-6));
                float away = distance(input.place, lerp(input.ends.xy, input.ends.zw, part)) - lerp(input.edges.x, input.edges.y, part);
                float soft = max(lerp(input.edges.z, input.edges.w, part), .004);
                return smoothstep(soft, -soft, away);
            }
            ENDHLSL
        }

        // The robot, as it is
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment

            float4 Vertex(float4 positionOS : POSITION) : SV_POSITION
            {
                float3 place = mul(_GiantToLamp, float4(TransformObjectToWorld(positionOS.xyz), 1)).xyz;
                return OnPicture(place.xy / max(place.z, .01), place.z);
            }

            half4 Fragment() : SV_Target
            {
                return 1;
            }
            ENDHLSL
        }
    }
}
