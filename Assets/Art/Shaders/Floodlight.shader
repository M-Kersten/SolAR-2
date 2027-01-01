// The light of the floodlights around a launch pad, that hangs in the dust and the mist: one bundle for each, and a glow around its lamps when they
// shine at the player. Only what the lamps are, not what they shine on. That is painted.
Shader "SolAR/Floodlight"
{
    Properties
    {
        [NoScaleOffset] _Clouds("Dust in the light (B)", 2D) = "grey" {}
        _Color("Color", Vector) = (1, .86, .64, 0)
        _Beam("How bright a bundle is", Float) = .17
        _Glow("How bright the glow is", Float) = .85
        _GlowSize("Radius of the glow, in metres", Float) = 6.5
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-2" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RocketLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half _Beam;
                half _Glow;
                float _GlowSize;
            CBUFFER_END

            TEXTURE2D(_Clouds);
            SAMPLER(sampler_Clouds);

            /// How strong the floodlights are is in red. Set by RocketFireView
            half4 _PadLight;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;    // Of a bundle, or where the lamps shine to
                half4 color : COLOR;         // Red: this is a glow
                float2 uv : TEXCOORD0;       // Around, and how far from the lamps. Or the corner of the glow
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half3 normalWS : TEXCOORD1;
                float3 toEye : TEXCOORD2;
                half2 glow : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                float3 toPlayer = LaunchPlayerPosition() - position;
                output.normalWS = half3(TransformObjectToWorldDir(input.normalOS));
                output.glow = 0;
                if (input.color.r > .5h)
                {
                    float3 ahead = normalize(toPlayer);
                    float3 side = normalize(cross(float3(0, 1, 0), -ahead));
                    float2 corner = input.uv * 2 - 1;
                    position += (side * corner.x + cross(-ahead, side) * corner.y) * _GlowSize;
                    // Seen from behind there is nothing
                    half facing = saturate(dot(output.normalWS, half3(ahead)));
                    output.glow = half2(1, facing * facing * facing);
                }

                output.positionCS = TransformWorldToHClip(position);
                output.uv = input.uv;
                output.toEye = toPlayer;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half light;
                if (input.glow.x > .5h)
                {
                    half2 place = half2(input.uv) * 2 - 1;
                    half away = dot(place, place);
                    half edge = saturate(1 - away);
                    light = (exp(-away * 60) + exp(-away * 6) * .22h) * edge * edge * input.glow.y * _Glow;
                }
                else
                {
                    // Seen through its middle there is more dust in it than at its side, so it has no edge
                    half thick = saturate(dot(normalize(input.normalWS), half3(normalize(input.toEye))));
                    half left = saturate(1 - half(input.uv.y));
                    half dust = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, float2(input.uv.x, input.uv.y * 1.3 - _Time.y * .018)).b;
                    light = thick * thick * left * left * (.45h + 1.1h * dust) * _Beam * smoothstep(0, .02h, half(input.uv.y));
                }

                return half4(_Color.rgb * (light * _PadLight.r), 0);
            }
            ENDHLSL
        }
    }
}
