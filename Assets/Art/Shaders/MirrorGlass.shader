// The glass of the travel mirror. It shows what a mirror would show there: the painting of this place, and the sun. The glass
// is old, so it is dull at its edge, with a few spots where the silver is gone.
Shader "SolAR/Mirror Glass"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Silver("Color Of The Silver", Color) = (.90, .92, .90, 1)
        _Dull("Color Of The Dull Edge", Color) = (.30, .27, .22, 1)
        _SunColor("Sun", Color) = (1, .96, .88, 1)
        /// The direction to the sun, and how far the painting is turned (cosine and sine). Set by SunMirrorView
        [HideInInspector] _ToSun("To Sun", Vector) = (0, 1, 0, 0)
        [HideInInspector] _PainterTurn("Turn Of The Painting", Vector) = (1, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Painting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Silver;
                half4 _Dull;
                half4 _SunColor;
                float4 _ToSun;
                float4 _PainterTurn;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float2 onGlass : TEXCOORD2; // in metres from the middle
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.onGlass = input.positionOS.xy;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Every eye sees something else in a mirror, and that is what makes it a mirror
                float3 ray = reflect(-GetWorldSpaceNormalizeViewDir(input.positionWS), normalize(input.normalWS));
                float3 toPainter = float3(ray.x * _PainterTurn.x - ray.z * _PainterTurn.y, ray.y, ray.x * _PainterTurn.y + ray.z * _PainterTurn.x);
                half3 color = SamplePainting(toPainter) * _Silver.rgb;
                float nearSun = length(cross(ray, _ToSun.xyz)) + 2 * step(dot(ray, _ToSun.xyz), 0);
                color += _SunColor.rgb * (saturate(1.6 - nearSun / .018) * 4 + .35 * exp(-nearSun * 16));

                float away = length(input.onGlass) / .0578;
                float spots = LitHash(floor(input.onGlass * 900)) * .06 + LitHash(floor(input.onGlass * 210 + 5)) * .10;
                half dull = smoothstep(.80, 1.06, away + spots);
                return half4(lerp(color, _Dull.rgb, dull * .85h), 1);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Unlit/DepthOnly"
    }
}
