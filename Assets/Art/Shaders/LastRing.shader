// What is left of Triton: first a narrow stream that runs ahead of the deck and behind it, all the way around the planet, and then a wide ring. The object lies
// in the plane of the ring, and has the radius of the planet. There is no depth for the planet, so every pixel works out itself if it is behind it.
Shader "SolAR/Last Ring"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        _Color("Ice of Triton", Color) = (.98, .88, .83, 1)
        _Dirt("Dirt between it", Color) = (.52, .43, .41, 1)
        _Blue("Light of the planet", Color) = (.10, .24, .48, 1)
        _Bright("Brightness in the sunlight", Float) = 1.05
        _Ring("From and to, and where the moon was (radii of the planet)", Vector) = (1.36, 2.74, 2.37, 0)
        _Sun("Way To The Sun, seen from this object", Vector) = (0, 1, 0, 0)
        _Start("Where the moon was (radians)", Float) = 0
        [Header(Set by MoonBreakView)]
        _Grown("How far it is", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-70" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _Dirt;
                half4 _Blue;
                float4 _Ring;
                float4 _Sun;
                float _Start;
                half _Bright;
                float _Grown;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 eye : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                // The other side of the planet is further away than the camera sees
                #if UNITY_REVERSED_Z
                output.positionCS.z = max(output.positionCS.z, output.positionCS.w * 3e-6);
                #else
                output.positionCS.z = min(output.positionCS.z, output.positionCS.w * (1 - 3e-6));
                #endif
                output.place = input.positionOS.xyz;
                output.eye = TransformWorldToObject(GetCameraPositionWS());
                return output;
            }

            /// Behind the planet: the line from the eyes meets the ball before it is here
            half IsBehind(float3 eye, float3 place)
            {
                float3 way = place - eye;
                float along = saturate(-dot(eye, way) / dot(way, way));
                float away = length(eye + way * along);
                return along < 1 ? 1 - smoothstep(1, 1 + 1.5 * fwidth(away), away) : 0;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 flat = input.place.xz;
                float away = length(flat);
                float turn = atan2(flat.x, flat.y) - _Start;
                turn -= TWO_PI * round(turn / TWO_PI);

                // First the stream comes around, and then it gets wide
                float around = saturate(_Grown * 1.7), wide = smoothstep(.25, 1, _Grown);
                half2 coarse = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, float2(turn * .35, away * .5), 0).gb;
                half there = 1 - smoothstep(around * 3.6 - .45, around * 3.6, abs(turn) + (coarse.y - .5h) * .5h);
                float inner = lerp(_Ring.z - .035, _Ring.x, wide), outer = lerp(_Ring.z + .035, _Ring.y, wide), soft = lerp(.03, .05, wide);
                there *= smoothstep(inner - soft, inner + soft, away) * smoothstep(outer + soft, outer - soft, away);
                clip(there - .003h);

                // Bands, each with its own number of stones. Fine ones disappear where they are too far away to see
                float blur = fwidth(away);
                half band = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, float2(.37, away * .83), 0).b * .55h + SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, float2(.71, away * 3.1), 1).b * .45h;
                half narrow = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(turn * .12 + _Time.y * .0004, away * 9)).b * .55h + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(turn * .2, away * 31)).b * .45h;
                band = saturate((band - .30h) * 2.2h + (narrow - .5h) * 1.15h);
                // Two of them are empty
                half2 gaps = smoothstep(half2(.026, .011), half2(.040, .019), abs(half(away) - half2(2.06, 1.60)));
                band *= gaps.x * gaps.y;

                // Close by they are heaps of stones, that are pulled out along their way
                float2 metres = float2((turn * away * 380 + _Time.y * 1.1) * .30, away * 380);
                half stones = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, metres * .031).g * .5h + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, metres * .0083 + .4).g * .5h;
                half near = 1 - smoothstep(.0012, .010, blur);
                half thick = saturate(.12h + .84h * band) * lerp(1, saturate((stones - .2h) * 2.2h), near * .34h);

                float3 sun = _Sun.xyz;
                float along = dot(input.place, sun);
                float aside = length(input.place - sun * along);
                half lit = along < 0 ? smoothstep(.985, 1.015, aside) : 1;
                half3 ice = lerp(_Dirt.rgb, _Color.rgb, saturate(band * 1.05h + (stones - .5h) * near * .5h));
                half3 color = ice * (_Bright * lit * (.70h + .5h * lerp(.55h, stones, near * .7h))) + ice * _Blue.rgb / half(away * away) * 1.6h;
                half cover = thick * there * (1 - IsBehind(input.eye, input.place));
                return half4(color * cover, cover);
            }
            ENDHLSL
        }
    }
}
