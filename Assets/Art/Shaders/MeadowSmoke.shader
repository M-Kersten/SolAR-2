// The smoke of a chimney far away: a strip that always turns to the player, with noise that goes up in it. The mesh is a plain square
// strip from 0 to 1, and this shader gives it its shape.
Shader "SolAR/Meadow Smoke"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise that repeats", 2D) = "grey" {}
        _Color("Color, and how thick at most", Color) = (.4, .4, .5, .4)
        _AtNight("Color at night", Color) = (.05, .06, .09, .3)
        _Shape("Wide at the chimney, wide at the top, high (metres)", Vector) = (.4, 3.2, 16, 0)
        _Wind("Where the wind takes the top (metres)", Vector) = (5, 0, 1, 0)
        _Rise("Metres in a second", Float) = .55
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-85" "RenderPipeline" = "UniversalPipeline" }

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

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);
            half4 _Color;
            half4 _AtNight;
            float4 _Shape;
            float4 _Wind;
            float _Rise;
            half _Nightfall;

            struct Attributes
            {
                /// X from -1 to 1 over the strip, Y from 0 to 1 along it
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 places : TEXCOORD0;
                float2 strip : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float up = input.positionOS.y;
                float3 middle = _Wind.xyz * up * up + float3(0, _Shape.z * up, 0);
                float slow = _Time.y * .35 - up * 4;
                middle.xz += float2(sin(slow), cos(slow * .8)) * .5 * up;
                // It is so far away that both eyes see the same side of it
                float3 toPlayer = TransformWorldToObject(_WorldSpaceCameraPos) - middle;
                float3 side = normalize(float3(-toPlayer.z, 0, toPlayer.x));
                float wide = lerp(_Shape.x, _Shape.y, sqrt(up)) * .5;
                output.positionCS = TransformObjectToHClip(middle + side * (input.positionOS.x * wide));
                float gone = up * _Shape.z - _Time.y * _Rise;
                output.places = float4(input.positionOS.x * .12 + .3, gone * .09, input.positionOS.x * .2 + .7, gone * .17);
                output.strip = input.positionOS.xy;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half large = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.xy).r;
                half small = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.zw).r;
                half2 strip = input.strip;
                half edge = saturate(1 - strip.x * strip.x);
                half4 color = lerp(_Color, _AtNight, _Nightfall);
                half thick = saturate((large + small) * 1.3h - .55h - strip.y * .35h) * edge * edge * (1 - strip.y) * saturate(strip.y * 30);
                return half4(color.rgb, color.a * thick);
            }
            ENDHLSL
        }
    }
}
