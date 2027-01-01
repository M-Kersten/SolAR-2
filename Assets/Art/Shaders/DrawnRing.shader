// A circle on a quad, drawn by hand like the ones on the map in the passport: not quite round, and its end passes its start.
// A thin edge of ink keeps it clear in front of something bright. Alpha is how much of what is behind it goes away, also of
// the camera picture of the headset.
Shader "SolAR/Drawn Ring"
{
    Properties
    {
        [MainColor] _Color("Line", Color) = (.965, .867, .69, 1)
        _HeldColor("Line over it while the player holds still", Color) = (.941, .541, .365, 1)
        _Ink("Edge", Color) = (.078, .157, .165, 1)
        _InkStrength("Edge Strength", Range(0, 1)) = .5
        _InFrontOf("In front of what is further away than this, in metres", Float) = 3
        [Header(Set by DrawnRingView)]
        _Width("Width (part of the radius)", Range(0, .3)) = .07
        _EdgeWidth("Edge (part of the radius)", Range(0, .3)) = .055
        _Strength("Strength", Range(0, 1)) = 1
        _Drawn("How much is drawn", Range(0, 1)) = 1
        _Held("How much is drawn over it", Range(0, 1)) = 0
        _Check("Check mark", Range(0, 1)) = 0
        _Shape("Its own shape", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half4 _Color;
            half4 _HeldColor;
            half4 _Ink;
            half _InkStrength;
            float _InFrontOf;
            float _Width;
            float _EdgeWidth;
            half _Strength;
            float _Drawn;
            float _Held;
            half _Check;
            float _Shape;

            /// From the middle of the quad to the line. DrawnRingView needs the same number
            #define LINE_PLACE .72
            /// The line goes round a bit more than once, and moves outwards meanwhile. Both in rounds and in parts of the radius
            #define LENGTH 1.07
            #define DRIFT .075
            #define ROUND 6.28319
            #define FAINT_EDGE .6

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(place);
                output.fromMiddle = (input.uv * 2 - 1) / LINE_PLACE;

                // Both eyes see it as far away as the place that it is drawn around, or they would see it double. But a hill
                // halfway must not cut it in two, so what hides it is decided as if it were close
                float3 eye = GetCameraPositionWS();
                float4 closer = TransformWorldToHClip(lerp(eye, place, min(1, _InFrontOf / distance(eye, place))));
                output.positionCS.z = closer.z / closer.w * output.positionCS.w;
                return output;
            }

            float FromSegment(float2 p, float2 a, float2 b)
            {
                float2 pa = p - a, ba = b - a;
                return length(pa - ba * saturate(dot(pa, ba) / dot(ba, ba)));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float away = length(input.fromMiddle);
                float pixel = max(fwidth(away), 1e-4) * 1.5;
                // Clockwise, and every circle starts somewhere else
                float turn = frac(atan2(input.fromMiddle.x, input.fromMiddle.y) / ROUND + _Shape);

                half ink = 0, held = 0, edge = 0;
                for (int lap = 0; lap < 2; lap++)
                {
                    float along = turn + lap;
                    float path = 1 + DRIFT * (along - .5) + .016 * sin(ROUND * (2 * along + 3 * _Shape)) + .009 * sin(ROUND * (3 * along + 7 * _Shape));
                    // Nobody presses equally hard all the way round, and a pen lands and leaves lightly
                    half press = .8 + .2 * sin(ROUND * (along + 5 * _Shape)) + .08 * sin(ROUND * (4 * along + 2 * _Shape));
                    press *= lerp(.4, 1, smoothstep(0, .05, along) * smoothstep(LENGTH, LENGTH - .05, along));
                    float past = max(0, along - _Drawn * LENGTH) * ROUND;
                    float beside = length(float2(away - path, past)) - _Width * press / 2;
                    half here = saturate(.5 - beside / pixel) * step(1e-4, _Drawn);
                    half shade = saturate(1 - max(0, beside) / _EdgeWidth) * step(1e-4, _Drawn);
                    ink = max(ink, here);
                    edge = max(edge, shade * shade);
                    held = max(held, here * saturate((_Held * LENGTH - along) * 40 + .5) * step(1e-4, _Held));
                }

                // A small check beside it, for a place where the player has been
                float2 badge = input.fromMiddle - float2(.8, -.8);
                float fromCheck = min(FromSegment(badge, float2(-.15, .01), float2(-.05, -.11)), FromSegment(badge, float2(-.05, -.11), float2(.17, .16))) - _Width * .5;
                half check = saturate(.5 - fromCheck / pixel) * _Check;
                half checkEdge = saturate(1 - max(0, fromCheck) / _EdgeWidth) * _Check;

                half solid = max(ink * max(_Strength, held), check);
                // A faint line would be lost in front of something bright, so its edge stays clearer
                half edgeStrength = min(2 * _Strength, max(_Strength, FAINT_EDGE));
                half alpha = max(solid, max(edge * edgeStrength, checkEdge * checkEdge) * _InkStrength);
                half3 color = lerp(_Color.rgb, _HeldColor.rgb, held) * solid + _Ink.rgb * (alpha - solid);
                return half4(color, alpha);
            }
            ENDHLSL
        }
    }
}
