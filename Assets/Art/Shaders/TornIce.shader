// A crack that tears through the ice while the player looks. The ground was painted a second time with that crack in it, and every spot of this
// sheet knows when the crack gets there. The sheet lies a tiny bit in front of the painted ground.
Shader "SolAR/Torn Ice"
{
    Properties
    {
        [NoScaleOffset] _Painting("The ground with the crack", 2D) = "grey" {}
        _Part("Where that is in the painting of 360 degrees (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _Shade("Light In A Shadow", Color) = (.14, .14, .14, 1)
        [HDR] _Fresh("Light that comes out of fresh ice", Color) = (.10, .42, .60, 1)
        _Glow("Pointed At", Range(0, 1)) = 0
        [HideInInspector] _Front("How far the crack has come", Float) = 0
        [HideInInspector] _Flash("How fresh it is", Float) = 0
    }

    SubShader
    {
        // After the painted ground, its sky and its rim
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-105" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Painting.hlsl"
            #include "Sunlight.hlsl"
            #include "ContactShade.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Part;
                half4 _Shade;
                half4 _Fresh;
                half _Glow;
                float _Front;
                half _Flash;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// When the crack gets here, from 0 to 1, and how much closer the sheet is than the ground
                float2 when : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 fromPainter : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float4 shadowPlace : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.fromPainter = float4(input.positionOS.xyz, input.when.x);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz / input.when.y);
                output.shadowPlace = ShadowPlace(output.positionWS);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 part = (PlaceInPainting(input.fromPainter.xyz) - _Part.xy) / _Part.zw;
                half torn = smoothstep(0, .035, _Front - input.fromPainter.w);
                half light = SunInPlace(input.shadowPlace);
                half3 ice = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, part).rgb;
                half3 color = ice * lerp(_Shade.rgb, 1, light) * ContactShade(input.positionWS);
                // Only thick ice lets light through, and you know it by its blue. A shadow on the snow is grey
                half thick = saturate((ice.b + .004h) / (ice.r + .004h) * .625h - 1.19h);
                // Just behind the front the ice is still fresh. And while the player points at it, light comes out of the crack that is there already
                half fresh = torn * exp(-max(_Front - input.fromPainter.w, 0) * 7) * _Flash;
                half waiting = saturate(_Glow * 3) * thick * saturate(4.6 - input.fromPainter.w * 13);
                color += _Fresh.rgb * thick * max(fresh, waiting);
                torn = max(torn, waiting);
                float2 inside = smoothstep(0, .03, part) * smoothstep(0, .03, 1 - part);
                return half4(color, torn * inside.x * inside.y);
            }
            ENDHLSL
        }
    }
}
