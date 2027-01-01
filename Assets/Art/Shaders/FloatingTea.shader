// A ball of tea that floats, because everything on a falling deck does. It trembles when somebody pushes it, and like every ball of water it shows the world
// upside down.
Shader "SolAR/Floating Tea"
{
    Properties
    {
        [NoScaleOffset] _Painting("What is around (360 degrees)", 2D) = "grey" {}
        _Tea("What is left of the light after it went through one radius", Color) = (.93, .70, .40, 1)
        _Milk("Light that stays in it", Color) = (.150, .070, .018, 1)
        _Sun("Where the Sun is", Vector) = (0, 1, 0, 0)
        [HDR] _SunColor("Light of the Sun", Color) = (3, 2.8, 2.5, 1)
        _Cliff("The cliff on the left, which isn't in the painting", Color) = (.47, .53, .55, 1)
        _CliffTop("Where the cliff ends, as the sine of how high the player looks for that", Range(-1, 1)) = -.2
        _Axis("The line that it swings along", Vector) = (0, 1, 0, 0)
        _Swing("How far it is out of its round shape at this moment, for two ways of swinging", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+5" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Diamond.hlsl"

            half3 _Tea;
            half3 _Milk;
            float3 _Sun;
            half3 _SunColor;
            half3 _Cliff;
            half _CliffTop;
            float3 _Axis;
            float2 _Swing;

            /// How much water bends light
            static const float WaterIndex = 1.33;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normal : TEXCOORD0;
                float3 toEye : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                // It gets long and flat by turns, and pointed on one side and then on the other. The faster way is the one of a smaller ball
                float3 way = normalize(input.positionOS.xyz);
                float along = dot(way, _Axis);
                float size = 1 + _Swing.x * (1.5 * along * along - .5) + _Swing.y * (2.5 * along * along - 1.5) * along;
                float slope = _Swing.x * 3 * along + _Swing.y * (7.5 * along * along - 1.5);

                float3 place = TransformObjectToWorld(way * size);
                output.positionCS = TransformWorldToHClip(place);
                output.normal = TransformObjectToWorldDir(way * size - (_Axis - along * way) * slope);
                output.toEye = GetCameraPositionWS() - place;
                return output;
            }

            half3 Around(float3 way, half blur)
            {
                half cliff = smoothstep(-.10h, -.24h, way.x) * smoothstep(_CliffTop + .06h, _CliffTop - .06h, way.y);
                return lerp(PaintingAt(way, blur), _Cliff, cliff);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 normal = normalize(input.normal);
                float3 toEye = normalize(input.toEye);
                half straight = saturate(dot(normal, toEye));

                // Through a round ball, in at the front and out at the back
                float3 inside = refract(-toEye, normal, 1 / WaterIndex);
                float length = -2 * dot(inside, normal);
                float3 out0 = refract(inside, -normalize(normal + inside * length), WaterIndex);
                float3 through = dot(out0, out0) > .1 ? out0 : inside;
                half3 left = pow(abs(_Tea.rgb), length);
                half3 color = Around(through, 1.5) * left + _Milk * (.5 + .5 * length);
                color += _SunColor * left * pow(saturate(dot(through, _Sun)), 90);

                float3 mirrored = reflect(-toEye, normal);
                half side = 1 - straight;
                half square = side * side;
                half mirror = .02h + .98h * square * square * side;
                color = lerp(color, Around(mirrored, 2.5), mirror) + _SunColor * pow(saturate(dot(mirrored, _Sun)), 500);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
