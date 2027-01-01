// What the player looks through at Uranus: four corners drawn by hand, and between them the photo that is being made. The light
// on the film lies over the sky, so the player sees what their own movement does to the photo.
Shader "SolAR/Viewfinder"
{
    Properties
    {
        [MainColor] _Color("Line", Color) = (.965, .867, .69, 1)
        _HeldColor("Line when it goes well", Color) = (.941, .541, .365, 1)
        _Ink("Edge", Color) = (.078, .157, .165, 1)
        [Header(Set by ViewfinderView)]
        [NoScaleOffset] _Film("Light on the film", 2D) = "black" {}
        _Size("Size (degrees)", Vector) = (20, 15, 0, 0)
        _Strength("Strength", Range(0, 1)) = 1
        _Photo("Photo", Range(0, 1)) = 1
        _Held("It goes well", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-10" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "LongExposure.hlsl"

            TEXTURE2D(_Film);
            SAMPLER(sampler_Film);

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _HeldColor;
                half4 _Ink;
                float4 _Size;
                half _Strength;
                half _Photo;
                half _Held;
            CBUFFER_END

            /// In degrees: from the edge of the photo to the line, and how long and how thick that is
            #define MARGIN .55
            #define ARM 2.7
            #define LINE_WIDTH .25
            #define EDGE_WIDTH .2
            #define CROSS .55

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// In degrees from the middle
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = (input.uv - .5) * (_Size.xy + 2);
                return output;
            }

            /// Nobody draws a straight line by hand
            float Wobble(float along, float seed)
            {
                return .055 * sin(along * 1.9 + seed) + .03 * sin(along * 4.7 + seed * 2.3);
            }

            float FromLine(float2 p, float from, float to, float seed)
            {
                float past = p.x - clamp(p.x, from, to);
                return length(float2(past, p.y - Wobble(p.x, seed)));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 reach = _Size.xy / 2;
                float2 side = input.place >= 0 ? 1 : -1;
                float2 corner = reach - MARGIN;
                float2 p = abs(input.place);
                // The two lines of a corner cross each other a bit, like in a sketch
                float seed = side.x * 1.7 + side.y * 2.9;
                float beside = min(FromLine(float2(p.x, p.y - corner.y), corner.x - ARM, corner.x + .3, seed),
                    FromLine(float2(p.y, p.x - corner.x), corner.y - ARM * .85, corner.y + .22, seed + 4));
                beside = min(beside, min(FromLine(input.place, -CROSS, CROSS, 8), FromLine(input.place.yx, -CROSS, CROSS, 11)));
                beside -= LINE_WIDTH / 2;

                float pixel = max(fwidth(input.place.x), fwidth(input.place.y)) * 1.2;
                half ink = saturate(.5 - beside / pixel) * _Strength;
                half edge = saturate(1 - max(0, beside) / EDGE_WIDTH);
                edge *= edge * .5 * _Strength;

                float2 inside = saturate((reach - p) / max(pixel, .08));
                half3 photo = Develop(SAMPLE_TEXTURE2D(_Film, sampler_Film, input.place / _Size.xy + .5).rgb) * (inside.x * inside.y * _Photo);
                half4 color = half4(photo, max(photo.r, max(photo.g, photo.b)) * .92);

                half drawn = max(ink, edge);
                half3 lineColor = lerp(_Color.rgb, _HeldColor.rgb, _Held) * ink + _Ink.rgb * (drawn - ink);
                return half4(color.rgb * (1 - drawn) + lineColor, color.a * (1 - drawn) + drawn);
            }
            ENDHLSL
        }
    }
}
