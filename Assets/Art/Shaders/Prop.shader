// Real, used objects: wood, brass, enamel and paper, with baked pictures for colour, surface and relief. Words are drawn
// by UI Toolkit into a texture (see PrintedWords) and laid on the object, so they get the same light and wear.
Shader "SolAR/Prop"
{
    Properties
    {
        [MainTexture] _BaseMap("Color", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _SurfaceMap("Occlusion (R) Roughness (G) Metal (B)", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        _Metal("Metal", Range(0, 1)) = 1
        _Faded("Faded (not available)", Range(0, 1)) = 0
        _GlowColor("Lamp Behind It", Color) = (0, 0, 0, 1)
        _GlowFrom("Lamp Starts At X, In Metres", Float) = -100

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)

        [Header(Words)]
        [Toggle(_WORDS)] _HasWords("Has Words", Float) = 0
        [NoScaleOffset] _Words("Words (white on black)", 2D) = "black" {}
        _WordsOnProp("Place On The Prop (X Y Width Height)", Vector) = (0, 0, .1, .1)
        _WordsOnSheet("Place On The Sheet (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _WordsColor("Ink", Color) = (.114, .165, .161, 1)
        _WordsColorBelow("Second Ink", Color) = (.114, .165, .161, 1)
        _WordsSplit("Second Ink Below", Range(0, 1)) = 0
        _WordsWear("Wear", Range(0, .5)) = .22
        _WordsDepth("Cut In", Range(0, 1)) = 0
        _WordsFoil("Gold Foil", Range(0, 1)) = 0
        [Toggle] _WordsOnBack("On The Side Away From The Player", Float) = 0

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
            float4 _WordsOnProp;
            float4 _WordsOnSheet;
            half4 _BaseColor;
            half4 _GlowColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            half4 _SunColor;
            half4 _WordsColor;
            half4 _WordsColorBelow;
            float _GlowFrom;
            half _WordsSplit;
            half _WordsWear;
            half _WordsDepth;
            half _WordsFoil;
            half _WordsOnBack;
            half _Metal;
            half _Faded;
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
            #pragma multi_compile_local _ _WORDS
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "PropLighting.hlsl"

            TEXTURE2D(_SurfaceMap);
            SAMPLER(sampler_SurfaceMap);
            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);
            TEXTURE2D(_Words);
            SAMPLER(sampler_Words);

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
                half fogFactor : TEXCOORD4;
                float3 words : TEXCOORD5; // place in the words, and whether this side faces the player
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.fogFactor = ComputeFogFactor(output.positionCS.z);
                // The player sees a prop from the side of -Z, like a panel
                float side = _WordsOnBack > .5 ? -1 : 1;
                float2 place = float2(input.positionOS.x * side, input.positionOS.y);
                output.words = float3((place - _WordsOnProp.xy) / _WordsOnProp.zw + .5, -input.normalOS.z * side);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                PropSurface surface;
                half3 baked = SAMPLE_TEXTURE2D(_SurfaceMap, sampler_SurfaceMap, input.uv).rgb;
                surface.albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * _BaseColor.rgb;
                surface.occlusion = baked.r;
                surface.roughness = max(baked.g, .05h);
                surface.metal = baked.b * _Metal;

                #if defined(_WORDS)
                float2 place = input.words.xy;
                float2 onSheet = _WordsOnSheet.xy + saturate(place) * _WordsOnSheet.zw;
                half inside = all(abs(place - .5) < .5) && input.words.z > .5 ? 1 : 0;
                half ink = SAMPLE_TEXTURE2D(_Words, sampler_Words, onSheet).r * inside;
                half worn = ink > .01h ? PropInk(place * _WordsOnProp.zw * 1000, _WordsWear) : 0;
                // Cut letters catch the light on their lower edge
                half above = SAMPLE_TEXTURE2D(_Words, sampler_Words, onSheet + float2(0, .0011 / _WordsOnProp.w * _WordsOnSheet.w)).r * inside;
                surface.albedo = lerp(surface.albedo, half3(1, .92, .78), saturate(above - ink) * _WordsDepth * .5h);
                half3 inkColor = place.y < _WordsSplit ? _WordsColorBelow.rgb : _WordsColor.rgb;
                surface.albedo = lerp(surface.albedo, inkColor, ink * worn);
                half foil = ink * worn * _WordsFoil;
                surface.metal = lerp(surface.metal, .55h, foil);
                surface.roughness = lerp(surface.roughness, .32h, foil);
                #endif

                half gray = dot(surface.albedo, half3(.3, .59, .11));
                surface.albedo = lerp(surface.albedo, gray * half3(.62, .60, .55) + .06h, _Faded);

                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                surface.normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                float x = (input.words.x - .5) * _WordsOnProp.z + _WordsOnProp.x;
                half3 glow = _GlowColor.rgb * smoothstep(_GlowFrom - .003, _GlowFrom + .004, x);
                half3 color = PropShade(surface, input.positionWS, lamps) + surface.albedo * glow;
                return half4(MixFog(color, input.fogFactor), 1);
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
