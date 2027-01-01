// The lines of a drawing in the air, made by SketchPen. A line has a place in the room, and is turned to each eye, so it is as
// thick from every side. It appears as if somebody draws it: not everywhere as thick, and with an edge of ink that keeps it clear
// in front of something bright. All numbers in the mesh are in metres and in seconds.
Shader "SolAR/Sketch Line"
{
    Properties
    {
        _Ink("Edge", Color) = (.078, .157, .165, 1)
        _InkStrength("Edge Strength", Range(0, 1)) = .9
        _EdgeWidth("Edge Width, in metres", Range(0, .012)) = .01
        [Header(Set by SketchView)]
        _Step("Which step is drawn now", Float) = 0
        _StepTime("How long already", Float) = 100
        _Clock("Time, for what moves along a line", Float) = 0
        _Strength("Strength", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-8" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Sketch.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// Along the line
                float3 directionOS : NORMAL;
                half4 color : COLOR;
                /// The side (-1 or 1), how far along the line, how long that is, and how wide
                float4 shape : TEXCOORD0;
                /// When it starts, how long it takes, and the first and the last step that have it
                float4 times : TEXCOORD1;
                /// The length of a dash with its gap, how fast those go, 1 for the edge of ink, and where the first one is. A negative
                /// length is for dots
                float4 dashes : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
                /// How far aside, how far along, and the whole length
                float3 place : TEXCOORD0;
                /// Half of the width, how much is drawn, the length of a dash, and where the dashes are
                float4 pen : TEXCOORD1;
                half isEdge : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float shown = ShownOf(input.times.zw);
                if (shown <= 0)
                {
                    output.positionCS = float4(0, 0, -1, 1);
                    return output;
                }

                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                float3 along = TransformObjectToWorldDir(input.directionOS);
                float3 toEye = GetCameraPositionWS() - position;
                float pixel = length(toEye) * PixelSize;
                float size = length(TransformObjectToWorldDir(input.directionOS, false));
                float halfWidth = max(input.shape.w * size, pixel * 1.6) * .5;
                float reach = halfWidth + lerp(pixel * 1.5, _EdgeWidth * size, input.dashes.z);
                float3 aside = cross(along, toEye);
                position += aside * rsqrt(max(dot(aside, aside), 1e-8)) * (input.shape.x * reach);
                // A line on a ball is not half inside that
                position += normalize(toEye) * .004;

                output.positionCS = TransformWorldToHClip(position);
                output.color = half4(SRGBToLinear(input.color.rgb), input.color.a * shown * _Strength);
                output.place = float3(input.shape.x * reach, input.shape.yz * size);
                output.pen = float4(halfWidth, input.shape.z * size * DrawnOf(input.times), input.dashes.x * size, (input.dashes.y * _Clock + input.dashes.w) * size);
                output.isEdge = input.dashes.z;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float along = input.place.y;
                // Nobody presses equally hard all the way, and a pen lands and leaves lightly
                float press = .84 + .12 * sin(along * 31 + input.place.z * 40) + .06 * sin(along * 83);
                press *= lerp(.5, 1, smoothstep(0, .02, along) * smoothstep(input.place.z, input.place.z - .02, along));

                float past = max(-along, along - input.pen.y);
                float gap = abs(input.pen.z);
                if (gap > 0)
                {
                    float inDash = frac((along - input.pen.w) / gap) * gap;
                    float dash = max(0, input.pen.z * .56);
                    past = max(past, inDash < (gap + dash) * .5 ? inDash - dash : gap - inDash);
                }

                float beside = length(float2(input.place.x, max(0, past))) - input.pen.x * press;
                float pixel = max(fwidth(input.place.x), 1e-5);
                half ink = saturate(.5 - beside / pixel);
                half edge = saturate(1 - max(0, beside) / max(_EdgeWidth, 1e-4));
                half alpha = lerp(ink, edge * edge * (3 - 2 * edge) * _InkStrength, input.isEdge) * input.color.a * step(1e-4, input.pen.y);
                return half4(lerp(input.color.rgb, _Ink.rgb, input.isEdge) * alpha, alpha);
            }
            ENDHLSL
        }
    }
}
