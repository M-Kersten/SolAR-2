// An apple that loses its water. The model folds, and the pictures of a fresh skin turn into those of an old one. The light is the same as on other
// real things (see Prop.shader).
Shader "SolAR/Drying Apple"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        [NoScaleOffset] _SurfaceMap("Occlusion (R) Roughness (G)", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        [Header(Without water)]
        _Dried("How Dry It Is", Range(0, 1)) = 0
        [NoScaleOffset] _DriedMap("Color", 2D) = "white" {}
        [NoScaleOffset] _DriedSurfaceMap("Occlusion (R) Roughness (G)", 2D) = "white" {}
        [Normal][NoScaleOffset] _DriedNormalMap("Normal", 2D) = "bump" {}
        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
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
            half4 _BaseColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            half _Dried;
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
            #include "PropLighting.hlsl"

            TEXTURE2D(_SurfaceMap);
            TEXTURE2D(_NormalMap);
            TEXTURE2D(_DriedMap);
            TEXTURE2D(_DriedSurfaceMap);
            TEXTURE2D(_DriedNormalMap);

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
                float4 shadowPlace : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = input.uv;
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.shadowPlace = ShadowPlaceOn(output.positionWS, output.normalWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half2 baked = lerp(SAMPLE_TEXTURE2D(_SurfaceMap, sampler_BaseMap, input.uv).rg, SAMPLE_TEXTURE2D(_DriedSurfaceMap, sampler_BaseMap, input.uv).rg, _Dried);
                float3 relief = lerp(UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_BaseMap, input.uv)), UnpackNormal(SAMPLE_TEXTURE2D(_DriedNormalMap, sampler_BaseMap, input.uv)), _Dried);
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;

                PropSurface surface;
                surface.albedo = lerp(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb, SAMPLE_TEXTURE2D(_DriedMap, sampler_BaseMap, input.uv).rgb, _Dried);
                surface.occlusion = baked.r;
                surface.roughness = max(baked.g, .05h);
                surface.metal = 0;
                surface.normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = 0;
                return half4(PropShade(surface, input.positionWS, lamps, SunOn(input.shadowPlace)), 1);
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
            #include "Packages/com.unity.render-pipelines.universal/Shaders/ShadowCasterPass.hlsl"
            ENDHLSL
        }
    }
}
