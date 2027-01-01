// The anchor on the deck at Jupiter, and its chain: from the drum, over the wheel and down. All links are in one mesh, that never changes. Every link
// knows its own place on the chain, and here it gets its place in the world. Far below, the gas hides them more and more.
Shader "SolAR/Anchor Chain"
{
    Properties
    {
        [Toggle(_CHAIN)] _IsChain("The chain, not the anchor", Float) = 0
        [NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        [NoScaleOffset] _SurfaceMap("Occlusion (red), roughness (green), metal (blue)", 2D) = "grey" {}
        [NoScaleOffset] _Painting("What is behind it", 2D) = "black" {}
        _Haze("After this many metres two thirds of it is gone", Float) = 17
        [Header(The way of the chain. Y and Z in metres)]
        _Wheel("Middle of the wheel, and its radius", Vector) = (0, .150, .330, .026)
        _Rise("How steep it goes up to the wheel, in radians", Float) = .126
        [Header(Lamps)]
        _KeyColor("Key", Color) = (1, .97, .92, 1)
        _SkyColor("Sky", Color) = (.10, .11, .13, 1)
        _GroundColor("Ground", Color) = (.18, .13, .10, 1)
        [HideInInspector] _Phase("How far the links have moved, in metres", Float) = 0
        [HideInInspector] _End("How long the chain is, from the top of the wheel", Float) = .1
        [HideInInspector] _Swing("How far it swings for every metre, and in Y how much it trembles", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" "DisableBatching" = "True" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_vertex _CHAIN
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Painting.hlsl"
            #include "PropLighting.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            TEXTURE2D(_SurfaceMap);
            SAMPLER(sampler_SurfaceMap);
            /// How far the painting is turned to the right, in radians. Set by PaintedPlaceView
            float _PaintingTurn;

            CBUFFER_START(UnityPerMaterial)
                float _Haze;
                float4 _Wheel;
                float _Rise;
                half4 _KeyColor;
                half4 _SkyColor;
                half4 _GroundColor;
                float _Phase;
                float _End;
                float4 _Swing;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                /// Its place on the chain in metres, from the top of the wheel
                float2 link : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                /// In W how much the gas hides
                float4 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float3 behind : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// From a link that lies along Z to its place on the way of the chain
            void PutOnChain(inout float3 place, inout float3 normal, float at)
            {
                float arc = (HALF_PI + _Rise) * _Wheel.w;
                float turn = clamp(at / _Wheel.w, 0, HALF_PI + _Rise) - _Rise;
                float2 circle;
                sincos(turn, circle.x, circle.y);
                float3 along = float3(0, -circle.x, circle.y);
                float3 out_ = float3(0, circle.y, circle.x);
                float3 middle = _Wheel.xyz + out_ * _Wheel.w + along * (min(at, 0) + max(at - arc, 0));
                float down = max(at - arc, 0);
                middle += float3(_Swing.x * down, _Swing.y * saturate(down * 9), _Swing.z * down);
                place = middle + float3(1, 0, 0) * place.x + out_ * place.y + along * place.z;
                normal = float3(1, 0, 0) * normal.x + out_ * normal.y + along * normal.z;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz, normal = input.normalOS;
                #if defined(_CHAIN)
                float at = input.link.x + _Phase;
                PutOnChain(place, normal, at);
                // Below the anchor there is no chain
                place = at < _End ? place : _Wheel.xyz;
                #endif
                float3 positionWS = TransformObjectToWorld(place);
                float3 fromEyes = positionWS - GetCameraPositionWS();
                output.positionCS = TransformWorldToHClip(positionWS);
                output.positionWS = float4(positionWS, 1 - exp(-max(0, length(fromEyes) - 2) / _Haze));
                output.normalWS = TransformObjectToWorldNormal(normal);
                output.uv = input.uv;
                float turn, along_;
                sincos(_PaintingTurn, turn, along_);
                output.behind = float3(fromEyes.x * along_ - fromEyes.z * turn, fromEyes.y, fromEyes.x * turn + fromEyes.z * along_);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 baked = SAMPLE_TEXTURE2D(_SurfaceMap, sampler_SurfaceMap, input.uv).rgb;
                PropSurface surface;
                surface.albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb;
                surface.occlusion = baked.r;
                surface.roughness = max(baked.g, .05h);
                surface.metal = baked.b;
                surface.normal = normalize(input.normalWS);

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = 0;
                half3 color = PropShade(surface, input.positionWS.xyz, lamps);
                return half4(lerp(color, SamplePainting(input.behind), input.positionWS.w), 1);
            }
            ENDHLSL
        }
    }
}
