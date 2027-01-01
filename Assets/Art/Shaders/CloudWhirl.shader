// A dark whirl in the clouds, with a hole in the middle. It turns slowly, and the middle turns faster. Something glitters deep down in it.
Shader "SolAR/Cloud Whirl"
{
    Properties
    {
        [NoScaleOffset] _Whirl("The whirl from above", 2D) = "white" {}
        _Speed("Degrees in a second", Float) = 1.2
        _Color("Color", Color) = (1, 1, 1, 1)
        [HDR] _Through("Light that falls through the hole", Color) = (0, 0, 0, 1)
        [Toggle] _IsLit("There is light behind it", Float) = 0
        _Glitter("Something glitters in the hole", Range(0, 1)) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-40" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Whirl);
            SAMPLER(sampler_Whirl);
            float _Speed;
            half4 _Color;
            half3 _Through;
            half _IsLit;
            half _Glitter;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.uv * 2 - 1;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float sine, cosine;
                sincos(_Time.y * _Speed * .01745, sine, cosine);
                float2 turned = float2(input.place.x * cosine - input.place.y * sine, input.place.x * sine + input.place.y * cosine);
                half4 color = SAMPLE_TEXTURE2D(_Whirl, sampler_Whirl, turned * .5 + .5);

                // The hole is where the painting is darkest. Its edge is full of wisps
                half away = length(input.place);
                half hole = smoothstep(.11, .035, color.g) * smoothstep(.55, .34, away);
                half rest = saturate(1 - away);
                color *= _Color;
                color.rgb = lerp(color.rgb, _Through, hole * _IsLit) + _Through * (_IsLit * rest * rest * .10h);

                // Diamonds, or so they say
                float2 spots = input.place * 19;
                float2 cell = floor(spots);
                float chance = frac(sin(dot(cell, float2(127.1, 311.7))) * 43758.5453);
                float2 at = frac(spots) - .5 - (frac(chance * float2(17.3, 71.9)) - .5) * .6;
                half flash = pow(saturate(sin(_Time.y * (.6 + chance) + chance * 40)), 24);
                half deep = saturate(1 - length(input.place) * 2.4);
                color.rgb += half3(.8, 1, 1) * (smoothstep(.13, .02, length(at)) * flash * deep * step(.45, chance) * _Glitter);
                return color;
            }
            ENDHLSL
        }
    }
}
