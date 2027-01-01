// What a very strong wind takes along: soft rags of cloud, and thin streaks of ice and snow. All of it is one mesh, and flies along the Z axis of the object. A
// script counts how far the wind has blown. With the time instead of that, everything would jump when the wind gets stronger.
Shader "SolAR/Wind Rags"
{
    Properties
    {
        [NoScaleOffset] _Clouds("How thick (R) and how light (G)", 2D) = "white" {}
        [HDR] _Light("In the light", Color) = (.80, .90, 1, 1)
        [HDR] _Dark("Away from the light", Color) = (.17, .36, .60, 1)
        _Strength("How thick the rags are", Range(0, 1)) = .62
        [HDR] _Streaks("Streaks", Color) = (.80, .90, 1, 1)
        _Behind("Starts so far behind the player (metres)", Float) = 46
        _Length("Goes so far (metres)", Float) = 120
        _Travelled("How far the wind has blown (metres)", Float) = 0
        _Gust("A gust, from 0 to 1", Range(0, 1)) = 0
        _Amount("How much of it there is, from 0 to 1", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-40" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // The color is already multiplied by how thick it is
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            TEXTURE2D(_Clouds);
            SAMPLER(sampler_Clouds);

            CBUFFER_START(UnityPerMaterial)
                half4 _Light;
                half4 _Dark;
                half4 _Streaks;
                half _Strength;
                float _Behind;
                float _Length;
                float _Travelled;
                half _Gust;
                half _Amount;
            CBUFFER_END

            struct Attributes
            {
                /// Beside and above the way of the wind (XY), and where on that way it is at the start, from 0 to 1 (Z)
                float4 positionOS : POSITION;
                /// The corner, from -1 to 1 (XY), and half its length and width in metres (ZW)
                float4 corner : TEXCOORD0;
                /// How much faster than the wind (X), its place on the picture (YZ), and how clear it is (W). A streak has a W below 0
                float4 rag : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0;        // On the picture (XY), and the corner (ZW)
                half2 look : TEXCOORD1;          // How clear, and which part of it is a streak
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                bool isStreak = input.rag.w < 0;
                float passed = frac(input.positionOS.z + _Travelled * input.rag.x / _Length);
                float3 middle = float3(input.positionOS.xy, passed * _Length - _Behind);
                // It dances a bit around its way
                middle.xy += sin(float2(passed * 23 + input.rag.y * 40, passed * 19 + input.rag.z * 40)) * (isStreak ? .05 : .5);
                float3 middleWS = TransformObjectToWorld(middle);
                float3 along = normalize(TransformObjectToWorldDir(float3(0, 0, 1)));
                // Both eyes have to see the same rag, so it faces the point between them
                float3 toEyes = BetweenTheEyes() - middleWS;
                float3 aside = normalize(cross(along, toEyes));
                float longer = 1 + _Gust * .5;
                output.positionCS = TransformWorldToHClip(middleWS + along * (input.corner.x * input.corner.z * longer) + aside * (input.corner.y * input.corner.w));
                output.place = float4(input.rag.yz + input.corner.xy * float2(.24, .16), input.corner.xy);

                // Nothing starts or ends in the middle of the air, and nothing flies into a face
                half clear = abs(input.rag.w) * _Amount * smoothstep(0, .12, passed) * smoothstep(1, .72, passed);
                float away = length(toEyes);
                clear *= isStreak ? smoothstep(.9, 1.6, away) * (.45 + .55 * _Gust) : smoothstep(3.5, 9, away) * (.75 + .25 * _Gust);
                output.look = half2(clear, isStreak ? 1 : 0);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half2 corner = half2(input.place.zw);
                half2 edge = saturate(1 - corner * corner);
                half soft = edge.x * edge.y;
                UNITY_BRANCH
                if (input.look.y > .5h)
                    return half4(_Streaks.rgb, .35h) * (soft * soft * input.look.x);

                half2 cloud = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, input.place.xy).rg;
                // Thin at the ends, so that it isn't a square with clouds on it
                half cover = saturate(cloud.r * 1.3h - (1 - soft) * .6h) * smoothstep(0, .5h, soft) * _Strength * input.look.x;
                half3 color = lerp(_Dark.rgb, _Light.rgb, saturate(cloud.g + corner.y * .22h));
                return half4(color * cover, cover);
            }
            ENDHLSL
        }
    }
}
