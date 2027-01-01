// The cloud of a volcano on a moon without air. Every grain goes its own way like a ball that you throw: up, over the top and down again. So
// from far away it looks like an umbrella, or like a fountain. For every place on this square there are two ways to throw a grain there, a steep
// one and a flat one, and both are worked out here. Then the grains stream along those ways, as fast as gravity lets them.
Shader "SolAR/Plume"
{
    Properties
    {
        [NoScaleOffset] _Grains("Clouds (B) and grain (G)", 2D) = "grey" {}
        [HDR] _Color("In the sunlight", Color) = (.62, .70, .84, 1)
        [HDR] _Hot("Close to the lava", Color) = (1.5, .42, .09, 1)
        _HotReach("How high that is, as a part of it all", Range(.01, 1)) = .22
        _Flat("The flattest throw, as a slope", Range(.2, 4)) = 1.1
        _TopTime("Seconds until a grain is at the top", Float) = 7
        _Strength("Brightness", Range(0, 4)) = 1
        _Fine("How fine the threads are", Float) = 5
        [HideInInspector] _Age("Seconds since it started", Float) = 0
        [HideInInspector] _Left("Seconds since it stopped", Float) = 0
        [HideInInspector] _Power("How strong it is", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-85" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            // It is lit, and it hides a bit of what is behind it
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Grains);
            SAMPLER(sampler_Grains);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _Hot;
                half _HotReach;
                float _Flat;
                float _TopTime;
                half _Strength;
                float _Fine;
                float _Age;
                float _Left;
                half _Power;
            CBUFFER_END

            struct Attributes
            {
                /// A square from (-1, 0) to (1, 1) with the hole in the middle of its lower side. 1 is as high as a grain comes
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.positionOS.xy * float2(2, 1);
                return output;
            }

            /// How much there is of the grains that were thrown with this slope and now are at this distance
            half Thread(float slope, float x, float side, float layer)
            {
                float steep = rsqrt(1 + slope * slope);
                // In units of the time to the top of a grain that goes straight up
                float passed = x * .5 / steep;
                float left = _Time.y / _TopTime - passed;
                float start = _Age / _TopTime;
                half there = smoothstep(0, .10, start - passed) * smoothstep(-.12, .12, passed - _Left / _TopTime);
                float turn = atan(slope) * _Fine;
                half3 wide = SAMPLE_TEXTURE2D(_Grains, sampler_Grains, float2(turn * .16 * side + layer, left * .20)).rgb;
                half3 fine = SAMPLE_TEXTURE2D(_Grains, sampler_Grains, float2(turn * .55 * side + layer * 1.7, left * .31 + layer)).rgb;
                half clumps = smoothstep(.26h, .80h, wide.b * .62h + fine.b * .50h);
                // Not many are thrown flat, and those that go straight up are the most
                half many = smoothstep(_Flat, _Flat * 2.6, slope);
                return there * many * (.16h + 1.3h * clumps) * (.72h + .56h * fine.g);
            }

            half Layer(float2 place, float side, float layer)
            {
                float x = max(abs(place.x), .004);
                float under = 1 - place.y - x * x * .25;
                float root = sqrt(max(under, 0));
                float steep = 2 * (1 + root) / x, flat = 2 * (1 - root) / x;
                // Where many ways come together, at the edge of the umbrella, it is the brightest
                half edge = min(rsqrt(max(under, .0025)), 6) * .42h;
                half soft = smoothstep(0, .035, under);
                half threads = Thread(steep, x, side, layer) + Thread(flat, x, side, layer + .37) * step(0, flat);
                return threads * edge * soft;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 place = input.place;
                float side = place.x < 0 ? -1 : 1;
                // It is round, so in front and behind there is more of it. That seems closer to the middle
                half much = Layer(place, side, .13) * .62h + Layer(place * float2(1.42, 1.02), side, .71) * .52h;
                // The hole itself: everything comes out of it, close together
                float2 hole = place / float2(.055 + .16 * place.y, .34);
                half jet = exp(-dot(hole, hole)) * smoothstep(0, .06, _Age / _TopTime) * smoothstep(.12, 0, _Left / _TopTime);
                much = (much + jet * 1.1h) * _Strength * _Power * smoothstep(0, .02, place.y) * smoothstep(2, 1.75, abs(place.x));
                half hot = exp(-max(place.y, 0) / _HotReach - abs(place.x) * 2.2);
                half3 color = lerp(_Color.rgb, _Hot.rgb, saturate(hot + jet * .4h));
                half cover = 1 - exp(-much * .85h);
                return half4(color * cover, cover * .72h);
            }
            ENDHLSL
        }
    }
}
