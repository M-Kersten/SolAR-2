// Lumps of ice that come loose from the cliff when the deck lets go. They fall just as fast as the deck, so they hang still beside it, the large ones and the
// small ones. When the deck brakes they go on without it. All of them are one mesh, and everything happens per corner.
Shader "SolAR/Ice Crumbs"
{
    Properties
    {
        _Color("Color of the frost", Color) = (.80, .80, .78, 1)
        _IceColor("Color of the ice", Color) = (.36, .56, .64, 1)
        _Sun("Where the Sun is", Vector) = (0, 1, 0, 0)
        _SunColor("Light of the Sun", Color) = (.95, .9, .84, 1)
        _Around("Light from all sides", Color) = (.24, .28, .31, 1)
        _FromCliff("Light that comes back from the cliff", Color) = (.34, .37, .38, 1)
        _Since("How many seconds ago they came loose. Below 0: they still lie on the cliff", Float) = -1
        _Behind("How far the deck has stayed behind, in metres", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half3 _Color;
            half3 _IceColor;
            float3 _Sun;
            half3 _SunColor;
            half3 _Around;
            half3 _FromCliff;
            float _Since;
            float _Behind;

            struct Attributes
            {
                /// On a lump of 1 metre around its own middle
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// Where it lies on the cliff, and its size, in metres
                float4 start : TEXCOORD0;
                /// How far it drifts away from there, and in how many seconds it does two thirds of that
                float4 drift : TEXCOORD1;
                /// The line that it turns around, and how fast, in radians per second
                float4 spin : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Turned(float3 way, float3 axis, float angle)
            {
                float sine, cosine;
                sincos(angle, sine, cosine);
                return way * cosine + cross(axis, way) * sine + axis * (dot(axis, way) * (1 - cosine));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float since = max(0, _Since);
                float3 axis = normalize(input.spin.xyz);
                float angle = input.spin.w * since;
                float3 middle = input.start.xyz + input.drift.xyz * (1 - exp(-since / input.drift.w));
                middle.y -= _Behind;
                float3 place = TransformObjectToWorld(middle + Turned(input.positionOS.xyz, axis, angle) * input.start.w);
                float3 normal = normalize(TransformObjectToWorldDir(Turned(input.normalOS, axis, angle)));
                float3 way = normalize(GetCameraPositionWS() - place);

                output.positionCS = TransformWorldToHClip(place);
                // Broken ice is blue on one side and white with frost on another
                half3 ice = lerp(_Color, _IceColor, frac(dot(input.normalOS, float3(3.7, 5.1, 7.3))) * .8);
                half sun = saturate(dot(normal, _Sun));
                half shine = pow(saturate(dot(normalize(_Sun + way), normal)), 60) * .8;
                output.color = ice * (_SunColor * sun + _Around * (1 + .3 * normal.y) + _FromCliff * saturate(-normal.x * .6 + .4)) + _SunColor * shine;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(input.color, 1);
            }
            ENDHLSL
        }
    }
}
