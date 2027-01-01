// Curtains of northern lights, on a ball around the player. They are endlessly far away, and hills and trees are in front. The polar lights of
// Jupiter are the same, only much further away.
Shader "SolAR/Northern Lights"
{
    Properties
    {
        [NoScaleOffset] _OpenSky("Where The Painting Has Open Sky (white)", 2D) = "white" {}
        [HDR] _Low("Lower Edge", Color) = (.55, 1.0, .62, 1)
        [HDR] _Middle("Middle", Color) = (.10, .95, .42, 1)
        [HDR] _High("Top", Color) = (.42, .16, .62, 1)
        _Strength("Brightness", Range(0, 3)) = 1
        _Rays("Rays In A Curtain", Float) = 34
        _Speed("They Move By Themselves", Float) = 0
        _Swing("How far they swing in the wind", Float) = .028
        _Glow("Pointed At", Range(0, 1)) = 0
        [HideInInspector] _Moved("Time", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-90" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_OpenSky);
            SAMPLER(sampler_OpenSky);
            /// How far the painting is turned to the right, in radians. Set by PaintedPlaceView
            float _PaintingTurn;

            CBUFFER_START(UnityPerMaterial)
                half4 _Low;
                half4 _Middle;
                half4 _High;
                half _Strength;
                float _Rays;
                float _Speed;
                float _Swing;
                half _Glow;
                float _Moved;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Along the curtain, and from its lower edge to its top
                float2 curtain : TEXCOORD0;
                /// Which curtain, and how bright it is here
                float2 light : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 curtain : TEXCOORD0;
                float3 direction : TEXCOORD1;
                half light : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Chance(float number)
            {
                return frac(sin(number * 91.345) * 4375.85);
            }

            /// Smooth hills and valleys, from 0 to 1
            half Hills(float place)
            {
                float start = floor(place);
                float passed = place - start;
                return lerp(Chance(start), Chance(start + 1), passed * passed * (3 - 2 * passed));
            }

            half OpenSkyAt(float3 direction)
            {
                direction = normalize(direction);
                float turn, along;
                sincos(_PaintingTurn, turn, along);
                float2 ahead = float2(direction.x * along - direction.z * turn, direction.x * turn + direction.z * along);
                float2 place = float2(atan2(ahead.x, ahead.y) * INV_TWO_PI, asin(clamp(direction.y, -1, 1)) * INV_PI) + .5;
                return SAMPLE_TEXTURE2D_LOD(_OpenSky, sampler_OpenSky, place, 0).r;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float time = _Moved + _Time.y * _Speed;
                float number = input.light.x * 37;
                float3 direction = normalize(mul((float3x3)UNITY_MATRIX_M, input.positionOS.xyz));
                // A curtain in a very slow wind
                direction.y += _Swing * sin(input.curtain.x * 9 + time * .21 + number);
                output.positionCS = TransformWorldToHClip(GetCameraPositionWS() + direction * 50);
                // As far away as the sky
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                output.curtain = float4(input.curtain, number, time);
                output.direction = direction;
                output.light = input.light.y * _Strength * (1 + .6 * _Glow);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float along = input.curtain.x + input.curtain.z;
                half height = input.curtain.y;
                float time = input.curtain.w;

                // Folds that wander along the curtain, and thin rays in them
                half folds = Hills(along * 7 + time * .11) * .65h + Hills(along * 17 - time * .19) * .35h;
                half rays = Hills(along * _Rays + time * .5) * .6h + Hills(along * _Rays * 2.7 - time * .8) * .4h;
                half light = smoothstep(.12h, .85h, folds) * lerp(1, rays * 1.7h, saturate(.35h + height));

                // A sharp lower edge. A bright place reaches higher
                half top = lerp(2.2h, 5.2h, 1 - folds);
                half shape = smoothstep(0, .07h, height) * exp(-height * top) * saturate((1 - height) * 4);
                half3 color = lerp(_Low.rgb, _Middle.rgb, smoothstep(.02h, .16h, height));
                color = lerp(color, _High.rgb, smoothstep(.28h, .85h, height));
                return half4(color * (light * shape * input.light * OpenSkyAt(input.direction)), 0);
            }
            ENDHLSL
        }
    }
}
