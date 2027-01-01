// The soft shapes of a drawing in the air, made by SketchPen: a ball, a mug, a ring. They hide the lines that are behind them, and
// something round gets its outline from every side.
Shader "SolAR/Sketch Wash"
{
    Properties
    {
        _Outline("Outline", Color) = (.965, .867, .69, 1)
        _OutlineWidth("Outline Width, in metres", Range(0, .02)) = .006
        [Header(Set by SketchView)]
        _Step("Which step is drawn now", Float) = 0
        _StepTime("How long already", Float) = 100
        _Clock("Time, for what moves along a line", Float) = 0
        _Strength("Strength", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-9" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite On
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Sketch.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                half4 color : COLOR;
                /// For something round: its radius in metres, or 0 for something without an outline. Then 1 when nobody can look inside
                float4 shape : TEXCOORD0;
                /// When it starts, how long it takes, and the first and the last step that have it
                float4 times : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
                float3 normalWS : TEXCOORD0;
                /// And behind that: nobody can look inside
                float4 toEye : TEXCOORD1;
                /// Radius, how much is drawn, how much of it is there, and how wide the outline is
                float4 pen : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float shown = ShownOf(input.times.zw);
                float drawn = DrawnOf(input.times);
                if (shown <= 0 || drawn <= 0)
                {
                    output.positionCS = float4(0, 0, -1, 1);
                    return output;
                }

                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                float size = length(TransformObjectToWorldDir(input.normalOS, false));
                output.positionCS = TransformWorldToHClip(position);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.toEye = float4(GetCameraPositionWS() - position, input.shape.y);
                output.color = half4(SRGBToLinear(input.color.rgb), input.color.a);
                output.pen = float4(input.shape.x * size, drawn, shown * _Strength, max(_OutlineWidth * size, length(output.toEye.xyz) * PixelSize * 1.6));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 normal = normalize(input.normalWS);
                float facing = dot(normal, normalize(input.toEye.xyz));
                // Otherwise the far side of a ball would shine through
                clip(input.toEye.w > .5 ? facing : 1);
                facing = abs(facing);
                half light = .78 + .22 * dot(normal, normalize(float3(-.45, .8, -.4)));

                half outline = 0;
                if (input.pen.x > 0)
                {
                    float fromEdge = input.pen.x * (1 - sqrt(saturate(1 - facing * facing)));
                    float pixel = max(fwidth(fromEdge), 1e-5);
                    outline = saturate(.5 - (fromEdge - input.pen.w) / pixel);
                    // It goes round like the pen does
                    float3 aside = mul((float3x3)UNITY_MATRIX_V, normal);
                    float turn = frac(atan2(aside.x, aside.y) / TWO_PI + 1);
                    outline *= saturate((input.pen.y * 1.05 - turn) * 30);
                }

                half body = input.color.a * saturate(input.pen.y * 1.6);
                half alpha = lerp(body, 1, outline) * input.pen.z;
                return half4(lerp(input.color.rgb * light, _Outline.rgb, outline) * alpha, alpha);
            }
            ENDHLSL
        }
    }
}
