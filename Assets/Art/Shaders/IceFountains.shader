// The fountains of Enceladus: gas and grains of ice that shoot out of a crack. Nothing slows them down there, so they go in straight lines, much faster than
// anything that a hand can throw. All of them are one mesh. Every fountain is a sheet that turns around its own way to face the player, and the grains are small squares
// that fly along inside it. The sun is behind them, so those that are closest to it are the brightest.
Shader "SolAR/Ice Fountains"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        [HDR] _Color("In the sunlight", Color) = (.80, .90, 1.05, 1)
        _Speed("Of the ice, in metres per second", Float) = 26
        _Power("Strength", Range(0, 3)) = 1
        _Sun("Way To The Sun", Vector) = (.69, .24, .69, 0)
        _Grain("Size of a grain at one metre, in metres", Float) = .0022
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // Lit from behind, and it hides a bit of the sky
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Speed;
                half _Power;
                float4 _Sun;
                float _Grain;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;    // The hole where it comes out
                float3 normalOS : NORMAL;        // Where it goes
                float4 place : TEXCOORD0;        // Across from -1 to 1, along from 0 to 1, its own number, and 1 for a grain
                float4 size : TEXCOORD1;         // How high it is to be seen, half as wide as it is there, half as wide as the hole, how bright
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0;        // Across, along, number, is a grain
                float4 size : TEXCOORD1;         // Metres along, half the width there, light, seconds for its whole length
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hash(float n) { return frac(sin(n * 127.1) * 43758.5453); }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 hole = TransformObjectToWorld(input.positionOS.xyz);
                float3 way = normalize(TransformObjectToWorldDir(input.normalOS));
                float high = input.size.x, isGrain = input.place.w, number = input.place.z;
                // Both eyes have to see the same sheet
                float3 eyes = BetweenTheEyes();
                float3 position;
                float light = input.size.w;
                if (isGrain > .5)
                {
                    float passed = frac(_Time.y * _Speed * (.75 + .5 * Hash(number * 3.1)) / high + Hash(number * 7.7));
                    float along = passed * high;
                    position = hole + way * along;
                    float3 toEye = eyes - position;
                    float away = length(toEye);
                    float3 right = normalize(cross(float3(0, 1, 0), toEye)), up = cross(toEye / away, right);
                    // A crystal that tumbles shines now and then
                    float shine = pow(abs(sin(_Time.y * (2 + 5 * Hash(number * 1.7)) + number * 51)), 6);
                    float size = _Grain * away * (.5 + 1.1 * Hash(number * 9.3)) * (.35 + .65 * shine);
                    position += (right * input.place.x + up * (input.place.y * 2 - 1)) * size;
                    light *= (.25 + 1.4 * shine) * smoothstep(0, .03, passed) * pow(1 - passed, 1.6);
                    output.place = float4(input.place.x, input.place.y * 2 - 1, number, 1);
                    output.size = float4(along, 1, 0, 0);
                }
                else
                {
                    float along = input.place.y * high;
                    position = hole + way * along;
                    float3 side = cross(way, eyes - position);
                    float wide = lerp(input.size.z, input.size.y, input.place.y);
                    position += side / max(length(side), 1e-3) * input.place.x * wide;
                    output.place = float4(input.place.x, input.place.y, number, 0);
                    output.size = float4(along, wide, 0, high);
                }

                // Small grains throw most of the light on, away from the sun
                float toSun = saturate(dot(normalize(position - eyes), normalize(_Sun.xyz)));
                output.size.z = light * (.42 + 1.5 * pow(toSun, 5));
                output.positionCS = TransformWorldToHClip(position);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half light = half(input.size.z) * _Power;
                if (input.place.w > .5)
                {
                    half round = saturate(1 - dot(input.place.xy, input.place.xy));
                    half much = round * round * light * 1.6h;
                    return half4(_Color.rgb * much, 0);
                }

                float across = input.place.x, along = input.place.y, number = input.place.z, metres = input.size.x, high = input.size.w;
                // Threads that go out from the hole: the same place across stays the same place, all the way up
                float2 thread = float2(across * .19 + number * .37, metres * .012 * (30 / high) - _Time.y * _Speed / high * .36 + number);
                float2 fine = float2(across * .83 + number * 1.9, metres * .03 * (30 / high) - _Time.y * _Speed / high * .85);
                half3 wide = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, thread).rgb;
                half3 thin = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, fine).rgb;
                half clumps = smoothstep(.22h, .85h, wide.b * .66h + thin.b * .42h);
                half threads = (.30h + 1.15h * clumps) * (.70h + .60h * thin.g);
                half edge = saturate(1 - half(across * across));
                // The middle is thick and the sides are thin. It is the same ice, but wider and wider, so there is less of it on every spot
                half body = edge * edge * (.45h + .75h * half(exp(-across * across * 7)));
                half less = half(rcp(1 + 5.5 * along)) * half(pow(saturate(1 - along), .9)) * smoothstep(0, .012, along);
                half much = body * less * threads * light;
                half cover = 1 - exp(-much * 1.25h);
                return half4(_Color.rgb * cover, cover * .62h);
            }
            ENDHLSL
        }
    }
}
