// Thin mist that lies low over the land and drifts. Upright sheets that follow the ground (close_by.py): what stands between two of them is
// in front of one and behind the other, and that is what makes it far away.
Shader "SolAR/Mist"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise that repeats", 2D) = "grey" {}
        _Color("Color, and how thick at most", Color) = (.35, .37, .48, .5)
        _Size("How wide the noise is, and how high (metres, parts of the sheet)", Vector) = (26, 3, 0, 0)
        _Drift("Metres in a second", Float) = .22
        _AtNight("Color at night", Color) = (.05, .07, .11, .5)
    }

    SubShader
    {
        // After the sky and the stars, and before everything else that you can see through
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-80" "RenderPipeline" = "UniversalPipeline" }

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
            float4 _Size;
            float _Drift;
            half _Nightfall;

            struct Attributes
            {
                float4 positionOS : POSITION;
                half4 color : COLOR;
                /// Metres along the sheet, and from 0 at the ground to 1 at the top
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 places : TEXCOORD0;
                half4 color : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                // Every sheet has its own part of the noise
                float2 place = float2(input.uv.x / _Size.x, input.uv.y / _Size.y + length(input.positionOS.xz) * .137);
                float moved = _Time.y * _Drift / _Size.x;
                output.places = float4(place + float2(moved, 0), place * float2(2.3, 1.7) + float2(-moved * 1.6, .37));
                output.color = lerp(_Color, _AtNight, _Nightfall);
                output.color.a *= input.color.a;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half large = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.xy).r;
                half small = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.places.zw).r;
                half thick = saturate((large * .65h + small * .35h) * 2.2h - .55h);
                return half4(input.color.rgb, input.color.a * thick);
            }
            ENDHLSL
        }
    }
}
