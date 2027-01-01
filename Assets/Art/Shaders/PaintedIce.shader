// Lumps of ice around the player with a painting laid over them, like SolAR/Painted. Every lump moves by itself: it drifts a little to
// and fro and rocks, and the painting stays on it. So near ice slides in front of far ice, also when the player keeps still.
// Crystals in the ice glint when they turn to the player.
Shader "SolAR/Painted Ice"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Drift("How far a lump drifts, as a part of its distance (XYZ)", Vector) = (.022, .004, .008, 0)
        _DriftTime("To and fro, in seconds: fastest and slowest", Vector) = (38, 70, 0, 0)
        _Rock("How far it rocks (radians)", Float) = .16
        _RockTime("To and fro, in seconds: fastest and slowest", Vector) = (22, 45, 0, 0)
        [Header(Light that the painting did not have)]
        _Tint("How white the ice is", Vector) = (1.15, 1.12, 1.05, 0)
        _Fill("Of Saturn and of all the ice around, in the shadows", Vector) = (.105, .092, .069, 0)
        _FillFolds("How bright the painting is where it gets half of that light", Float) = .055
        _Sun("Direction of the sun: on that side there is less of it", Vector) = (-.853, .269, -.448, 0)
        _Dust("Ice dust in between: its colour, and how much per metre", Vector) = (.44, .405, .34, .0045)
        [HDR] _Glint("Light of a crystal that glints", Color) = (1.4, 1.45, 1.5, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            float3 _Drift;
            float2 _DriftTime;
            float _Rock;
            float2 _RockTime;
            half3 _Glint;
            half3 _Tint;
            half3 _Fill;
            half _FillFolds;
            float3 _Sun;
            half4 _Dust;

            /// Crystals in the whole picture. About 3 pixels of the headset for each, or they would only flicker
            static const float2 Crystals = float2(1500, 750);
            /// The part of them that is large and smooth enough to glint
            static const float Smooth = .10;
            /// Saturn is straight ahead, just above the ice
            static const float3 ToSaturn = float3(0, .30, .954);
            /// The dust never hides more than this
            static const half MostDust = .5;
            /// A house of ice (metres) hardly rocks
            static const float House = 1.6;

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// The middle of the lump, in metres from the eyes: x and y
                float2 lump : TEXCOORD0;
                /// And z, with its radius
                float2 lumpToo : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                /// How far the crystals of this lump have turned
                nointerpolation float turn : TEXCOORD1;
                /// Light in the shadows, and how much of it follows the relief of the painting
                half4 fill : TEXCOORD2;
                /// Its colour here, and how much of it
                half4 dust : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// Between both eyes, so they see the same crystals
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 middle = float3(input.lump, input.lumpToo.x);
                float4 chance = frac(sin(dot(middle, float3(12.9, 78.2, 37.7)) * float4(1, 1.31, 1.77, 2.23)) * 43758.5453);
                float4 other = frac(chance * 17.13 + chance.yzwx * 5.71);

                float rock = sin((_Time.y / lerp(_RockTime.x, _RockTime.y, chance.x) + chance.y) * TWO_PI);
                float angle = rock * _Rock * saturate(House / max(input.lumpToo.y, .01));
                float3 axis = normalize(other.xyz - .5 + 1e-3);
                float sine, cosine;
                sincos(angle, sine, cosine);
                float3 arm = input.positionOS.xyz - middle;
                arm = arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));

                float3 swing = sin((_Time.y / lerp(_DriftTime.x, _DriftTime.y, chance.z) + float3(chance.w, other.w, other.x)) * TWO_PI);
                float3 place = middle + arm + swing * _Drift * length(middle);

                output.positionCS = TransformObjectToHClip(place);
                output.fromPainter = input.positionOS.xyz;
                // A lump is about round, so the way from its middle is good enough
                half toSaturn = dot(normalize(arm), ToSaturn);
                float away = length(middle);
                // Between the player and the sun they see the dark side of a lump, and only half of this light gets there
                half toSun = saturate(dot(middle / away, _Sun));
                output.fill = half4(_Fill * ((.55 + .65 * toSaturn) * (1 - .5 * toSun)), .25 + .75 * smoothstep(0, .6, toSun));
                // On the side of the sun and behind the player there is less light in it
                output.dust = half4(_Dust.rgb * (.55 + .45 * middle.z / away), (1 - exp(-away * _Dust.w)) * MostDust);
                // Leaning also changes which crystals the player sees
                output.turn = rock * .9 + chance.x * 7 + dot(PlayerPosition(), float3(2.3, 3.1, 1.7));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = PlaceInPainting(input.fromPainter);
                half3 color = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place).rgb;

                float2 crystal = place * Crystals;
                float2 cell = floor(crystal);
                float2 aside = crystal - cell - .5;
                float chance = LitHash(cell);
                // Only for a moment, when its smooth side comes past
                half shine = pow(abs(sin((input.turn + chance * 9) * PI)), 60);
                shine *= step(1 - Smooth, LitHash(cell + 71)) * saturate(1.15 - 3.2 * dot(aside, aside) * 1.6);
                // In the shade there is nothing to glint in
                shine *= smoothstep(.30h, .62h, color.g);
                // As much light as the painting has there: in a fold there comes less of it too. Added as an even colour it would wash out all relief
                half folds = lerp(1, 2 * color.g / (color.g + _FillFolds), input.fill.a);
                color = color * _Tint + input.fill.rgb * folds;
                color = lerp(color, input.dust.rgb, input.dust.a);
                return half4(color + shine * _Glint, 1);
            }
            ENDHLSL
        }
    }
}
