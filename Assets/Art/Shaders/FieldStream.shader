// Sparks that spiral along a magnetic field line: far away from a moon, close past the deck, and far away to the pole of Jupiter. Most of them
// keep together in a few strands that turn around each other. In one mesh: every spark is a square that knows its number, where it is around the
// line and how far from it. PoleLightsView moves the first one.
Shader "SolAR/Field Stream"
{
    Properties
    {
        [HDR] _Color("Light", Color) = (.75, .55, 1.6, 1)
        [Header(The line in metres)]
        _From("From", Vector) = (0, 30, 60, 0)
        _Over("Pulled to", Vector) = (6, 6, 8, 0)
        _Past("And to", Vector) = (5, 0, 8, 0)
        _To("To", Vector) = (30, -8, 50, 0)
        [Header(Sparks)]
        _Size("As long as one, in metres and one metre away", Float) = .05
        _Turns("Rounds along the whole line", Float) = 6
        _Strands("Strands", Float) = 3
        _Wide("As wide as this, one metre away", Float) = .045
        _Lap("Seconds for the whole line", Float) = 7
        [HideInInspector] _Front("How far the first ones are", Float) = 0
        [HideInInspector] _Strength("Strength", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" "DisableBatching" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float4 _From;
                float4 _Over;
                float4 _Past;
                float4 _To;
                float _Size;
                float _Turns;
                float _Strands;
                float _Wide;
                float _Lap;
                float _Front;
                half _Strength;
            CBUFFER_END

            struct Attributes
            {
                /// Where it starts on the line (0-1), where it is around it (0-1), and how far from it (0-1)
                float4 positionOS : POSITION;
                /// Its corner, and two numbers by chance
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 corner : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 OnLine(float t)
            {
                float s = 1 - t;
                return _From.xyz * (s * s * s) + _Over.xyz * (3 * s * s * t) + _Past.xyz * (3 * s * t * t) + _To.xyz * (t * t * t);
            }

            /// 0 at the moon and at the pole, 1 between them. At both ends the line comes straight at the eyes, and all its rounds would lie on
            /// top of each other, like a ball
            float Between(float3 middle)
            {
                float3 way = normalize(middle);
                return smoothstep(0, .2, min(distance(way, normalize(_From.xyz)), distance(way, normalize(_To.xyz))));
            }

            /// @param isLoose 1 = anywhere around the line, 0 = in one of the strands
            float3 SparkAt(float t, float3 seed, float isLoose)
            {
                float3 middle = OnLine(t);
                float3 ahead = normalize(OnLine(t + .01) - middle);
                float3 side = normalize(cross(ahead, float3(0, 1, .01)));
                float3 up = cross(side, ahead);
                float strand = (floor(seed.y * _Strands) + .5 + (frac(seed.y * _Strands) - .5) * .30) / _Strands;
                float turn = (lerp(strand, seed.y, isLoose) + t * _Turns) * TWO_PI;
                // About as wide everywhere, seen from the deck. It comes out of the moon, and gets narrow again where it hits the air
                float wide = length(middle) * _Wide * lerp(.05, 1, Between(middle));
                wide *= lerp(.72 + .28 * seed.z, .2 + 1.5 * seed.z, isLoose);
                return middle + (side * cos(turn) + up * sin(turn)) * wide;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 seed = input.positionOS.xyz;
                float speed = lerp(.85, 1.15, input.corner.z);
                float t = frac(seed.x + _Time.y / _Lap * speed);
                float isLoose = step(.80, input.corner.w);
                float3 middle = TransformObjectToWorld(SparkAt(t, seed, isLoose));
                float3 next = TransformObjectToWorld(SparkAt(t + .004, seed, isLoose));
                float3 toEyes = GetCameraPositionWS() - middle;
                float away = length(toEyes);
                float3 ahead = normalize(next - middle);
                float3 aside = normalize(cross(ahead, toEyes));
                // Larger further away, or nobody would see them there
                float size = _Size * (.35 + pow(away, .82)) * lerp(.45, 1.1, frac(input.corner.w * 7));
                float3 positionWS = middle + ahead * (input.corner.y * size) + aside * (input.corner.x * size * .13);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.corner = input.corner.xy;
                // Behind the first ones, and soft at both ends of the line
                half there = smoothstep(_Front + .02, _Front - .05, t) * saturate(t * 14) * saturate((1 - t) * 30);
                half core = lerp(1, .45h * (1 - seed.z * .7h), isLoose) * lerp(.4h, 1, Between(OnLine(t)));
                output.light = lerp(_Color.rgb, _Color.gbr, .35h * input.corner.z) * (_Strength * there * core * saturate(away - .7));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half along = 1 - abs(input.corner.y);
                half across = 1 - input.corner.x * input.corner.x;
                half head = .35h + .65h * saturate(input.corner.y + .2h);
                return half4(input.light * (along * across * across * head), 0);
            }
            ENDHLSL
        }
    }
}
