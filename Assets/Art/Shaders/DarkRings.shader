// The rings of Uranus: ten narrow bands of loose stones, as dark as coal. The mesh lies in the plane of the rings, around the middle of the planet,
// in radii of the planet. Every corner knows the middle of its band, so a band never gets thinner than the headset can show: then it gets fainter.
Shader "SolAR/Dark Rings"
{
    Properties
    {
        _Color("Color", Color) = (.46, .44, .42, 1)
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        _Lumps("How uneven they are", Range(0, 1)) = .5
        _Speed("Rounds of the stones in a minute", Float) = .02
        _Thinnest("Half as wide as this at a metre from the eyes, or wider", Float) = .0010
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-28" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half3 _Color;
            half _Lumps;
            float3 _Sun;
            float _Speed;
            float _Thinnest;

            struct Attributes
            {
                /// On the middle of the band, or a bit above or below the plane for a thick one
                float4 positionOS : POSITION;
                /// -1 at its inner edge and 1 at its outer edge (X), and how far around (Y)
                float2 side : TEXCOORD0;
                /// Half its width (X), how much it covers (Y)
                float2 band : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0; // across, around, radius, cover
                float3 fromMiddle : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 position = input.positionOS.xyz;
                float radius = length(position.xz);
                float3 outward = float3(position.x, 0, position.z) / radius;
                float metres = length(TransformObjectToWorldDir(outward, false));
                float3 look = TransformObjectToWorld(position) - GetCameraPositionWS();
                float away = length(look);
                // Seen from the side a band looks thinner than it is
                float seen = length(cross(TransformObjectToWorldDir(outward), look / away));
                float half_ = max(input.band.x, _Thinnest * away / metres / max(seen, .12));
                position += outward * (half_ * input.side.x);
                output.positionCS = TransformObjectToHClip(position);
                output.fromMiddle = position;
                output.place = float4(input.side.x, input.side.y, radius, input.band.y * min(1, input.band.x / half_));
                return output;
            }

            float Hash(float2 cell)
            {
                float3 p = frac(float3(cell.xyx) * .1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            /// Clumps along the ring, from 0 to 1. COUNT of them in a round
            float Clumps(float around, float lane, float count)
            {
                float at = around * count;
                float cell = floor(at);
                float part = smoothstep(0, 1, at - cell);
                return lerp(Hash(float2(fmod(cell, count), lane)), Hash(float2(fmod(cell + 1, count), lane)), part);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                // The closer to the planet, the faster they go round
                float around = frac(input.place.y - _Time.y / 60 * _Speed * pow(max(input.place.z, 1), -1.5));
                float lane = floor(input.place.z * 400);
                half lumps = .6h * Clumps(around, lane, 420) + .4h * Clumps(around, lane + 7 + floor(input.place.x * 2.5), 3100);
                half across = saturate((1 - abs(input.place.x)) * 2.2h);
                half cover = input.place.w * across * lerp(1, .25h + 1.5h * lumps, _Lumps);

                // Behind the planet they are in its shadow
                float along = dot(input.fromMiddle, _Sun);
                half lit = along < 0 ? smoothstep(.98, 1.01, length(input.fromMiddle - _Sun * along)) : 1;
                return half4(_Color * (.03h + .97h * lit) * (.75h + .5h * lumps), saturate(cover));
            }
            ENDHLSL
        }
    }
}
