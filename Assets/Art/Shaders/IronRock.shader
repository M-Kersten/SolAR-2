// A rock that fell from space. It is iron, and the wind polished it, so the sky of Mars is in it. When it just fell, it
// still glows.
Shader "SolAR/Iron Rock"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        [NoScaleOffset] _Day("Sky By Day", 2D) = "grey" {}
        [NoScaleOffset] _Night("Sky In The Evening", 2D) = "grey" {}
        _Sun("Sunlight", Range(0, 4)) = 1.7
        _FromSky("Light From Above", Color) = (.62, .44, .36, 1)
        _FromGround("Light From Below", Color) = (.40, .20, .12, 1)
        _Polish("How Much It Mirrors", Range(0, 2)) = 1
        _Heat("Hot", Range(0, 1)) = 0
        _Glow("Light Up", Range(0, 1)) = 0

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
            half4 _FromSky;
            half4 _FromGround;
            half4 _BaseColor;
            half _Sun;
            half _Polish;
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
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Gale.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float4 tangentWS : TEXCOORD3;
                float3 onRock : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.onRock = input.positionOS.xyz;
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = input.uv;
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 metal = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb;
                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                float3 normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);
                float3 toEyes = GetWorldSpaceNormalizeViewDir(input.positionWS);

                Light sun = GetMainLight(TransformWorldToShadowCoord(input.positionWS));
                half3 sunlight = sun.color * (_Sun * sun.shadowAttenuation);
                half3 light = sunlight * saturate(dot(normal, sun.direction));
                light += Dusk(lerp(_FromGround.rgb, _FromSky.rgb, normal.y * .5 + .5));
                half3 color = metal * (light * .45h + _Glow);

                // What it mirrors: the sky, or the ground below the horizon
                float3 mirrored = reflect(-toEyes, normal);
                half3 around = lerp(Dusk(_FromGround.rgb) * .5h, GaleSky(mirrored, 6), smoothstep(-.2, .25, mirrored.y));
                // Iron is grey, also under a red sky
                around = lerp(dot(around, half3(.3, .6, .1)).xxx, around, .55h);
                half edge = pow(1 - saturate(dot(normal, toEyes)), 4);
                half shine = pow(saturate(dot(normal, normalize(toEyes + sun.direction))), 60) * 3.2h;
                // Only a part of it, or the rock looks like glass
                color += around * lerp(metal * .75h, .5h, edge * .5h) * _Polish + sunlight * shine;

                // The thick parts stay hot the longest
                half noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.onRock.xy * .6 + input.onRock.z * .4).r;
                half heat = saturate(_Heat * 1.7h - (1 - noise) * .9h);
                // Dark red, then orange. The side that is turned away looks darker, or you don't see the shape anymore
                half3 embers = lerp(half3(.5, .03, .005), half3(1.25, .36, .05), heat) * heat;
                color = color * (1 - .75h * heat) + embers * (.35h + .65h * saturate(dot(normal, toEyes)));

                color = SoftWhite(color);
                return half4(lerp(color, GaleAir(), AirTo(input.positionWS)), 1);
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
