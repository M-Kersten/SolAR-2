// The ground of Triton on its last day, cut into pieces that each have a bottom of ice. As long as it is whole it looks like the painted ground. Then the pieces
// tremble, gaps open between them, and they fall apart: every piece moves as a whole, and further away they are bigger and faster, so it looks the same
// everywhere. Everything happens per corner, so it can be played backwards too.
Shader "SolAR/Breaking Moon"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [NoScaleOffset] _Noise("Grain of the ice (GB)", 2D) = "grey" {}
        _Shade("Light In A Shadow", Color) = (.30, .27, .28, 1)
        _Ice("Fresh ice", Color) = (.50, .74, .92, 1)
        _DeepIce("Fresh ice, deep down", Color) = (.035, .10, .19, 1)
        _Blue("Light of the planet", Color) = (.20, .52, 1.15, 1)
        [Header(Seen from this object)]
        _Sun("Way To The Sun", Vector) = (0, 1, 0, 0)
        _Planet("Way To The Planet", Vector) = (0, .3, .95, 0)
        [Header(Set by MoonBreakView)]
        _Broken("Seconds since it broke", Float) = 0
        _Shake("How much it trembles", Range(0, 1)) = 0
        _Gaps("How far the gaps are open", Range(0, 1)) = 0
        _Near("How near the planet is", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Painting.hlsl"
            #include "Sunlight.hlsl"
            #include "ContactShade.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Shade;
                half4 _Ice;
                half4 _DeepIce;
                half4 _Blue;
                float4 _Sun;
                float4 _Planet;
                float _Broken;
                float _Shake;
                float _Gaps;
                float _Near;
            CBUFFER_END

            /// How far away a piece is before it falls apart itself. A few stay around the deck
            #define STAYS_FROM .79
            static const float Heaviness = 3;
            static const float Haste = .105;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 piece : TEXCOORD0;   // The middle of its piece, and how big that is
                float2 depth : TEXCOORD1;   // 0 on the ground, and 1 at the bottom of the piece
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 fromPainter : TEXCOORD0;  // In W the depth
                float3 positionWS : TEXCOORD1;
                float4 shadowPlace : TEXCOORD2;
                half3 light : TEXCOORD3;         // What turning does to painted light, the sun on fresh ice, the light of the planet
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 DiceOf(float3 middle)
            {
                return frac(sin(float3(dot(middle, float3(12.99, 78.23, 37.72)), dot(middle, float3(39.35, 11.14, 83.16)), dot(middle, float3(73.16, 52.24, 9.15)))) * 4375.8545);
            }

            float3 TurnAround(float3 arm, float3 axis, float angle)
            {
                float sine, cosine;
                sincos(angle, sine, cosine);
                return arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));
            }

            /// Where the pieces go: away from the deck, most of them down, and those that are closer to the planet get ahead of the others
            void Move(float4 piece, inout float3 place, inout float3 normal)
            {
                float3 dice = DiceOf(piece.xyz), arm = place - piece.xyz;
                float away = length(piece.xz), size = piece.w;
                bool stays = dice.z > STAYS_FROM && size < 6 && away > 4;
                float3 outward = float3(piece.x, 0, piece.z) / max(away, .5);

                arm *= 1 - _Gaps * (.020 + .030 * dice.x);
                float3 offset = sin(_Time.y * float3(41, 37, 47) + dice * 40) * (size * .007 * _Shake);

                float time = max(0, _Broken - .7 * dice.x), gone = time * time / (time + Heaviness) * Haste;
                // Those that stay come to rest
                gone = stays ? .55 * (1 - exp(-gone / .55)) : gone;
                float rises = dice.y > .52 ? smoothstep(12, 45, away) : 0;
                float down = lerp(.55 + .55 * dice.y, -.42 * dice.y, rises);
                offset += (away + 3) * gone * (outward * (.32 + .5 * dice.z) - float3(0, down, 0));
                offset.x += .6 * gone * piece.z;

                float3 axis = normalize(dice.zxy * 2 - 1 + float3(.01, 0, .02));
                float turn = (stays ? gone * 1.4 + time * .05 : gone * (.6 + 1.7 * dice.x)) * (size < 60 ? 1 : .55);
                // It crumbles into what the ring is made of
                float left = stays ? 1 : 1 - smoothstep(4 + 5 * dice.y, 10 + 6 * dice.y, _Broken);
                place = piece.xyz + offset + TurnAround(arm, axis, turn) * left;
                normal = TurnAround(normal, axis, turn);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz, before = normalize(input.normalOS), normal = before;
                Move(input.piece, place, normal);
                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.shadowPlace = ShadowPlace(output.positionWS);
                output.fromPainter = float4(input.positionOS.xyz, input.depth.x);
                half sun = saturate(dot(normal, _Sun.xyz));
                output.light.x = clamp((sun + .14) / (saturate(dot(before, _Sun.xyz)) + .14), .12, 1.04);
                output.light.y = sun;
                output.light.z = saturate(dot(normal, _Planet.xyz) * .8 + .2);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half whole = saturate(1 - half(_Broken) * 2);
                half light = lerp(1, SunInPlace(input.shadowPlace), whole);
                half3 color = SamplePainting(input.fromPainter.xyz) * lerp(_Shade.rgb, 1, light) * lerp(1, ContactShade(input.positionWS), whole) * input.light.x;

                half depth = half(input.fromPainter.w);
                UNITY_BRANCH
                if (depth > .002h)
                {
                    float3 place = input.fromPainter.xyz;
                    float scale = .9 / (1 + length(place.xz) * .12);
                    half2 grain = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(place.x + place.z, place.y * 1.7) * scale).gb;
                    half3 ice = lerp(_Ice.rgb, _DeepIce.rgb, saturate(depth * 1.25h + (grain.y - .5h) * .5h)) * (.55h + .9h * grain.x);
                    color = lerp(color, ice * (.10h + 1.05h * input.light.y), smoothstep(.01h, .07h, depth + (grain.y - .5h) * .05h) * saturate(half(_Gaps + _Broken) * 5));
                }

                color += (color * .55h + .012h) * _Blue.rgb * (half(_Near) * input.light.z);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
