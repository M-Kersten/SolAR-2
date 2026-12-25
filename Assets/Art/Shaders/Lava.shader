// Lava: a dark crust in plates, and between them something that glows. For a lake, where the plates drift, and for a pancake
// that cools down until only the crust is left.
Shader "SolAR/Lava"
{
    Properties
    {
        [NoScaleOffset] _Lava("Cracks (R) Grain (G) Clouds (B)", 2D) = "grey" {}
        _Size("Metres In One Picture", Float) = 60
        _Side("How Far The Pattern Goes Down The Side", Float) = 0
        _Drift("Drift In One Round (metres)", Vector) = (5, 3, 0, 0)
        _Round("Round (seconds)", Float) = 40
        _Heat("Heat", Range(0, 1.5)) = 1
        _Crust("Crust", Color) = (.03, .022, .018, 1)
        _OldCrust("Crust That Is Older", Color) = (.09, .062, .045, 1)
        _FromAbove("Light From Above", Color) = (.8, .6, .4, 1)
        _FromBelow("Light From Below", Color) = (.3, .2, .12, 1)
        _Glow("Light Up", Range(0, 1)) = 0

        [HideInInspector] _BaseMap("Base Map", 2D) = "white" {}
        [HideInInspector] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        [HideInInspector] _Cutoff("Alpha Cutoff", Float) = .5
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/SurfaceInput.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _Drift;
            half4 _Crust;
            half4 _OldCrust;
            half4 _FromAbove;
            half4 _FromBelow;
            half4 _BaseColor;
            float _Size;
            float _Side;
            float _Round;
            half _Heat;
            half _Glow;
            half _Cutoff;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_Lava);
            SAMPLER(sampler_Lava);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                // From above, and on a side it goes on outwards. Otherwise there would be stripes on it
                output.place = (input.positionOS.xz + input.normalOS.xz * ((1 - input.positionOS.y) * _Side)) / _Size;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Two copies of the crust drift along and take turns. Before one is too far, the other takes over
                float first = frac(_Time.y / _Round);
                float second = frac(first + .5);
                float2 drift = _Drift.xy / _Size;
                half soft = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place * .31 + .13).b;
                float2 bend = (soft - .5) * float2(.11, -.08);
                half2 one = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place + bend - drift * (first - .5)).rg;
                half2 two = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place + bend + float2(.37, .61) - drift * (second - .5)).rg;
                half2 skin = lerp(one, two, abs(2 * first - 1));

                // Fresh lava glows everywhere, then only in the cracks, and in the end nowhere
                half heat = _Heat * (.30h + 1.1h * skin.r + .55h * (soft - .5h)) + (_Heat - 1) * .9h;
                half3 glow = half3(smoothstep(.36h, .88h, heat), smoothstep(.58h, 1.42h, heat) * .74h, smoothstep(1.2h, 2.3h, heat) * .45h);

                Light sun = GetMainLight(TransformWorldToShadowCoord(input.positionWS));
                half3 normal = normalize(input.normalWS);
                half3 light = sun.color * (saturate(dot(normal, sun.direction)) * sun.shadowAttenuation) * .6h
                    + lerp(_FromBelow.rgb, _FromAbove.rgb, normal.y * .5h + .5h);
                half3 crust = lerp(_Crust.rgb, _OldCrust.rgb, saturate(skin.g * 1.3h - .15h + (soft - .5h) * .6h)) * light;
                // A crack that is cold is a dark line
                crust *= 1 - .6h * skin.r;
                half3 color = crust * (1 - .8h * glow.r) + glow + _Glow * half3(.50, .30, .14);
                return half4(color, 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex ShadowPassVertex
            #pragma fragment ShadowPassFragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/Shaders/ShadowCasterPass.hlsl"
            ENDHLSL
        }
    }
}
