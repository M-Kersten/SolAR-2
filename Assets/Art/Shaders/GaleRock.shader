// The rocks in Gale crater. The nine stones of the game lie under a layer of dust, that a laser blows away from the point
// where it hits. One of them gets a hole: red outside, but grey inside.
Shader "SolAR/Gale Rock"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Sun("Sunlight", Range(0, 4)) = 1.7
        _FromSky("Light From Above", Color) = (.62, .44, .36, 1)
        _FromGround("Light From Below", Color) = (.40, .20, .12, 1)

        [Header(Dust)]
        [Toggle(_DUST)] _HasDust("Under A Layer Of Dust", Float) = 0
        _Hit("Clean From Here (on the stone)", Vector) = (0, .3, -.3, 0)
        _Clean("Clean This Far (metres)", Float) = 0
        _Glow("Light Up", Range(0, 1)) = 0
        _Hole("Hole (X Y Z on the stone, radius)", Vector) = (0, 0, 0, 0)

        [HideInInspector] _Cutoff("Alpha Cutoff", Float) = .5
        [HideInInspector] _BaseColor("Tint", Color) = (1, 1, 1, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/SurfaceInput.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _Hit;
            float4 _Hole;
            half4 _FromSky;
            half4 _FromGround;
            half4 _BaseColor;
            float _Clean;
            half _Sun;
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
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma shader_feature_local _DUST
            #include "Gale.hlsl"
            #include "Sunlight.hlsl"

            // In metres
            #define THICKNESS .014

            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                float2 more : TEXCOORD1; // how bright this rock is
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float4 shadowPlace : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float4 tangentWS : TEXCOORD3;
                float4 onStone : TEXCOORD4; // the place on the stone, and how bright it is
                half4 air : TEXCOORD5;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// 1 where the dust still lies. Its edge is ragged
            half DustLeft(float3 place, half noise)
            {
                return smoothstep(-.05, .05, distance(place, _Hit.xyz) + noise * .22 - _Clean);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                output.onStone = float4(place, 1);
                #if defined(_DUST)
                half noise = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, (place.xy + place.z * .8) / .9, 0).r;
                place += input.normalOS * (THICKNESS * DustLeft(place, noise));
                #else
                output.onStone.w = input.more.x * HighDust(TransformObjectToWorld(place));
                #endif

                float3 positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.air = AirBetween(positionWS);
                output.uv = input.uv;
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.shadowPlace = ShadowPlaceOn(positionWS, output.normalWS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * input.onStone.w;
                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));

                #if defined(_DUST)
                float3 place = input.onStone.xyz;
                half3 noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, (place.xy + place.z * .8) / .9).rgb;
                half dust = DustLeft(place, noise.r);
                albedo = lerp(albedo, half3(.300, .135, .072) * (.72h + .5h * noise.r + .14h * (noise.b - .5h)), dust * .965h);
                relief.xy *= 1 - dust * .86;

                // Drilled: powder from inside lies around a dark hole
                float fromHole = distance(place, _Hole.xyz) / max(_Hole.w, 1e-4);
                half powder = smoothstep(1, .45, fromHole + (noise.b - .5) * .5) * step(1e-3, _Hole.w);
                albedo = lerp(albedo, half3(.41, .42, .41) * (.8h + .4h * noise.g), powder);
                half hole = smoothstep(.30, .27, fromHole) * step(1e-3, _Hole.w);
                albedo *= 1 - .94h * hole;
                relief.xy *= 1 - hole;
                #endif

                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                float3 normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);

                Light sun = SunOn(input.shadowPlace);
                half3 light = sun.color * (_Sun * saturate(dot(normal, sun.direction)) * sun.shadowAttenuation);
                light += Dusk(lerp(_FromGround.rgb, _FromSky.rgb, normal.y * .5 + .5));
                half3 color = SoftWhite(albedo * (light + _Glow));
                return half4(color * input.air.a + input.air.rgb, 1);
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
