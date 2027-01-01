// A little moon in the hand of the player. It gives way when they squeeze it, and then it gets hot inside: first the volcanoes glow, then the
// cracks between them. The map has the colour of the ground, and in alpha where it gets hot.
Shader "SolAR/Kneaded Moon"
{
    Properties
    {
        [NoScaleOffset] _Map("Ground (RGB) and where it gets hot (A)", 2D) = "grey" {}
        _Axis("From which side it is squeezed (as seen from the moon)", Vector) = (0, 0, 1, 0)
        _Squeeze("How flat it is", Range(0, 1)) = 0
        _Warmth("How warm it is", Range(0, 1)) = 0
        _Rough("Rough", Range(0, 1)) = .8
        [HideInInspector] _GlowColor("Lamp Behind It", Color) = (0, 0, 0, 1)
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _Axis;
            half4 _GlowColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            float _Squeeze;
            half _Warmth;
            half _Rough;
        CBUFFER_END

        /// It gets flat between two fingers, and wider all around. What is inside keeps its room
        float3 Kneaded(float3 place, out float3 stretch)
        {
            float3 axis = normalize(_Axis.xyz);
            float flat = 1 - .36 * _Squeeze;
            float wide = rsqrt(flat);
            stretch = float3(flat, wide, 0);
            float along = dot(place, axis);
            return (place - along * axis) * wide + along * axis * flat;
        }

        float3 KneadedNormal(float3 normal, float3 stretch)
        {
            float3 axis = normalize(_Axis.xyz);
            float along = dot(normal, axis);
            return normalize((normal - along * axis) / stretch.y + along * axis / stretch.x);
        }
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
            #include "MoltenLake.hlsl"

            TEXTURE2D(_Map);
            SAMPLER(sampler_Map);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float4 shadowPlace : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 stretch;
                float3 place = Kneaded(input.positionOS.xyz, stretch);
                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(KneadedNormal(input.normalOS, stretch));
                output.shadowPlace = ShadowPlaceOn(output.positionWS, output.normalWS);
                output.place = input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 place = normalize(input.place);
                float2 onMap = float2(atan2(place.x, place.z) * INV_TWO_PI, asin(clamp(place.y, -1, 1)) * INV_PI) + .5;
                // Where the two ends of the map meet, the place jumps a whole round. Without that there is a line of dots
                float2 stepX = ddx(onMap), stepY = ddy(onMap);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                half4 map = SAMPLE_TEXTURE2D_GRAD(_Map, sampler_Map, onMap, stepX, stepY);

                PropSurface surface;
                surface.albedo = map.rgb;
                surface.normal = normalize(input.normalWS);
                surface.occlusion = 1;
                surface.roughness = _Rough;
                surface.metal = 0;
                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = 0;
                // It breathes a little, like embers
                half beat = .92h + .08h * sin(_Time.y * 5.1 + onMap.x * 40);
                half heat = saturate(map.a - .82h * (1 - _Warmth)) * 5.6h * _Warmth * beat;
                half3 color = PropShade(surface, input.positionWS, lamps, SunOn(input.shadowPlace)) + surface.albedo * _GlowColor.rgb;
                color = color * (1 - .75h * saturate(heat)) + HeatColor(heat);
                // The heat inside shines through its skin
                color += half3(.30h, .055h, .008h) * _Warmth * _Warmth * (.35h + .65h * map.a);
                return half4(color, 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ColorMask 0

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment

            float4 Vertex(float4 position : POSITION) : SV_POSITION
            {
                float3 stretch;
                return TransformObjectToHClip(Kneaded(position.xyz, stretch));
            }

            half4 Fragment() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
