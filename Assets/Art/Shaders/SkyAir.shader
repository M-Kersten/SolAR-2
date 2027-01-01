// The thin air around a planet that you see from space: a faint glow outside its edge, where the Sun shines. A ball that is a bit larger than the
// planet, of which only the far side is drawn: the planet itself is in front of the rest.
Shader "SolAR/Sky Air"
{
    Properties
    {
        _Color("Color", Color) = (.40, .60, .64, 1)
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        _Planet("Radius of the planet, when this ball is 1", Range(.8, 1)) = .95
        _Near("Bright, close to the edge: strength (X), and how fast it is gone (Y)", Vector) = (.45, 160, 0, 0)
        _Wide("Faint, further out: strength (X), and how fast it is gone (Y)", Vector) = (.06, 45, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-30" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Front

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half3 _Color;
            float _Planet;
            float3 _Sun;
            float2 _Near;
            float2 _Wide;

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
                output.place = input.positionOS.xyz;
                output.eye = TransformWorldToObject(GetCameraPositionWS());
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                // Where the look comes closest to the middle of the planet
                float3 look = normalize(input.place - input.eye);
                float3 closest = input.eye - look * dot(input.eye, look);
                float outside = max(length(closest) / _Planet - 1, 0);
                half glow = _Near.x * exp(-outside * _Near.y) + _Wide.x * exp(-outside * _Wide.y);
                // Gone before this ball ends
                glow *= saturate((1 / _Planet - 1 - outside) * 60);
                half sunny = smoothstep(-.1h, .4h, dot(normalize(closest), _Sun));
                return half4(_Color * (glow * sunny), 0);
            }
            ENDHLSL
        }
    }
}
