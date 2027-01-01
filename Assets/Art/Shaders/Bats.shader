// A few bats at dusk. Each of them has a round of its own above the land, with quick turns, and comes by now and then.
// One mesh for all of them (close_by.py), and the graphics chip does the flying.
Shader "SolAR/Bats"
{
    Properties
    {
        _Color("Color against the sky", Color) = (.10, .09, .12, 1)
        _Middle("The middle of where they fly (metres)", Vector) = (-6, 7, 22, 0)
        _Reach("How far around that", Vector) = (22, 3.5, 11, 0)
        _Wide("From wing to wing (metres)", Float) = .42
        _Speed("Rounds in a second", Float) = .045
        _Beats("Wing beats in a second", Float) = 7
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half4 _Color;
            float4 _Middle;
            float4 _Reach;
            float _Wide;
            float _Speed;
            float _Beats;

            struct Attributes
            {
                /// On a bat that is 1 wide
                float4 positionOS : POSITION;
                /// How far out on a wing, from -1 to 1, and the number of the bat
                float2 wing : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 PlaceOf(float number, float time)
            {
                float t = time * _Speed * (.8 + .5 * number) * TWO_PI + number * 40;
                float3 place = float3(sin(t) + .30 * sin(t * 3.1 + number * 9), .6 * sin(t * 2.3 + number * 21) + .3 * sin(t * 7.7), cos(t * .9 + number * 5) + .25 * sin(t * 4.3));
                return _Middle.xyz + place * _Reach.xyz;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float number = input.wing.y;
                float3 middle = PlaceOf(number, _Time.y);
                float3 way = PlaceOf(number, _Time.y + .06) - middle;
                float3 ahead = normalize(way + float3(1e-4, 0, 0));
                float3 side = normalize(cross(float3(0, 1, 0), ahead));
                float3 up = cross(ahead, side);
                // It beats its wings, and glides for a moment
                float glide = smoothstep(.55, .8, sin(_Time.y * 1.7 + number * 30));
                float beat = sin(_Time.y * _Beats * TWO_PI * (.85 + .3 * number) + number * 50) * (1 - glide) + .25 * glide;
                float out_ = abs(input.wing.x);
                float3 place = input.positionOS.xyz;
                float lift = beat * (.42 * out_ + .12 * out_ * out_) - .05 * (1 - glide) * beat * (1 - out_);
                place.x *= 1 - .25 * abs(beat) * out_;
                output.positionCS = TransformObjectToHClip(middle + (side * place.x + up * (place.y + lift) + ahead * place.z) * _Wide);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(_Color.rgb, 1);
            }
            ENDHLSL
        }
    }
}
