// What flies up when somebody lands. Two kinds of squares are in one mesh. Soft puffs of dust need air: they shoot out along the ground, slow
// down, grow and get thin. Grains fly in arcs. Without air they all fly as far as they were thrown, and fall. Where each of them is follows from
// the time since the landing, so no script has to move anything. Its origin is on the ground, under who lands.
Shader "SolAR/Landing Dust"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Four puffs", 2D) = "white" {}
        [MainColor] _Color("Color", Color) = (.6, .4, .3, 1)
        _Ring("Where it starts: smallest and largest distance from the middle (metres)", Vector) = (.35, .7, 0, 0)
        [Header(Puffs)]
        _Thick("How much they cover at the start", Range(0, 1)) = .35
        _Throw("Speed outwards and upwards (metres per second), slowing down (per second)", Vector) = (3.6, .5, 2.2, 0)
        _Size("Width at the start and at the end (metres)", Vector) = (.18, .8, 0, 0)
        _Life("How long they stay (seconds)", Float) = 1.6
        [Header(Grains)]
        _GrainColor("Color", Color) = (.6, .4, .3, 1)
        _GrainThrow("Speed outwards and upwards (metres per second), slowing down (per second)", Vector) = (1.2, .9, 0, 0)
        _Gravity("How fast they fall (metres per second, per second)", Float) = 3.7
        _GrainSize("Smallest and largest (metres)", Vector) = (.004, .011, 0, 0)
        _Lie("How long they lie on the ground before they are gone (seconds)", Float) = .5
        [HideInInspector] _Began("When it began", Float) = -100
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+5" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _GrainColor;
                float4 _Ring;
                float4 _Throw;
                float4 _Size;
                float4 _GrainThrow;
                float4 _GrainSize;
                float _Life;
                float _Gravity;
                float _Lie;
                float _Began;
                half _Thick;
            CBUFFER_END

            /// They don't all start at once. In seconds
            static const float Latest = .12;
            /// So close above the ground a puff is thinner, or the ground would cut it with a hard line. In metres
            static const float SoftFoot = .16;
            /// Smaller than a pixel a grain would flicker. At a metre from the eyes, in metres
            static const float SmallestGrain = .0011;

            struct Attributes
            {
                /// Two chances, and whether it is a puff
                float4 positionOS : POSITION;
                /// The corner of the square, from -1 to 1, and two more chances
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half4 color : TEXCOORD1;
                float2 fromMiddle : TEXCOORD2;
                float2 height : TEXCOORD3; // above the ground, and whether it is a puff
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes, so both eyes see the same dust
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            /// How far something gets that slows down, for each metre per second at its start
            float Gone(float time, float slowing)
            {
                return slowing > .01 ? (1 - exp(-slowing * time)) / slowing : time;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float around = input.positionOS.x * TWO_PI;
                float chance = input.positionOS.y;
                float isPuff = input.positionOS.z;
                float2 chances = input.corner.zw;
                float time = max(_Time.y - _Began - Latest * chances.x, 0);
                float start = lerp(_Ring.x, _Ring.y, chance);
                float force = lerp(.45, 1, chances.y);

                float outwards, height, size, seen;
                float2 corner = input.corner.xy;
                if (isPuff > .5)
                {
                    float gone = Gone(time, _Throw.z) * force;
                    outwards = start + _Throw.x * gone;
                    height = _Throw.y * gone + .05;
                    float grown = 1 - exp(-2.2 * time);
                    size = lerp(_Size.x, _Size.y, grown) * lerp(.7, 1.2, chances.x) * .5;
                    float left = saturate(1 - time / _Life);
                    seen = _Thick * left * saturate(time * 8);
                    height += size * .55;
                    // Each of them turned another way, and slowly turning further
                    float2 turn;
                    sincos(chances.y * TWO_PI + (chances.x - .5) * time * .9, turn.x, turn.y);
                    corner = float2(corner.x * turn.y - corner.y * turn.x, corner.x * turn.x + corner.y * turn.y);
                }
                else
                {
                    float up = _GrainThrow.y * lerp(.35, 1, chances.x);
                    float landed = 2 * up / _Gravity;
                    float flying = min(time, landed);
                    outwards = start + _GrainThrow.x * force * Gone(flying, _GrainThrow.z);
                    height = up * flying - .5 * _Gravity * flying * flying + .004;
                    size = lerp(_GrainSize.x, _GrainSize.y, chance * chance) * .5;
                    seen = saturate(1 - (time - landed) / _Lie) * (time > 0);
                }

                float3 way = float3(sin(around), 0, cos(around));
                float3 middle = TransformObjectToWorld(float3(0, 0, 0)) + way * outwards + float3(0, height, 0);
                float3 toPlayer = PlayerPosition() - middle;
                float distance = length(toPlayer);
                float drawn = isPuff > .5 ? size : max(size, SmallestGrain * distance);
                seen *= isPuff > .5 ? 1 : size / drawn;
                // What nobody sees has no size, and then nothing is drawn
                drawn *= seen > .004;
                float3 right = normalize(cross(float3(0, 1, 0), toPlayer));
                float3 up = cross(toPlayer / distance, right);
                float3 offset = (right * corner.x + up * corner.y) * drawn;

                output.positionCS = TransformWorldToHClip(middle + offset);
                output.fromMiddle = input.corner.xy;
                float2 cell = floor(float2(frac(chances.x * 2), frac(chances.y * 2)) * 2);
                output.uv = (input.corner.xy * .5 + .5 + cell) * .5;
                output.height = float2(height + offset.y, isPuff);
                // Every one a bit lighter or darker than the next, and the top of a puff catches more light
                half shade = lerp(.82h, 1.12h, chances.y) + (isPuff > .5 ? .10h * input.corner.y : 0);
                output.color = half4((isPuff > .5 ? _Color.rgb : _GrainColor.rgb) * shade, seen);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half away = dot(input.fromMiddle, input.fromMiddle);
                half cover = input.color.a;
                if (input.height.y > .5)
                {
                    half round = smoothstep(0, .75, 1 - away);
                    cover *= round * lerp(.35h, 1.1h, SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).a);
                    cover *= saturate(input.height.x / SoftFoot);
                }
                else
                    cover *= saturate((1 - away) * 3);
                return half4(input.color.rgb * cover, cover);
            }
            ENDHLSL
        }
    }
}
