// The last leaves of a tree. Now and then one comes loose, turns and swings down on the wind, and lies in the grass until the next round.
// One mesh for all of them, made by close_by.py, and the graphics chip does the falling.
Shader "SolAR/Falling Leaves"
{
    Properties
    {
        _Size("Size of a leaf (metres)", Float) = .045
        _Round("Seconds until the same leaf falls again", Float) = 70
        _Speed("How fast it falls (metres in a second)", Float) = .55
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
            #include "Painting.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"

            float _Size;
            float _Round;
            float _Speed;
            /// While the deck sails through a cloud: its colour, and in alpha how much it covers. Set by CloudBankView
            half4 _CloudAir;

            struct Attributes
            {
                /// Where the leaf hangs: the same for all its corners
                float4 positionOS : POSITION;
                half4 color : COLOR;
                float2 corner : TEXCOORD0;
                /// How far it falls (metres), and its number from 0 to 1
                float2 fall : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float number = input.fall.y;
                float since = frac(_Time.y / _Round + number) * _Round;
                float duration = input.fall.x / _Speed;
                // The last part of a round it lies still, and there it shrinks away in the grass
                float falls = min(since, duration);
                float swing = falls * (2.1 + number * 1.3) + number * 40;
                float3 place = input.positionOS.xyz;
                place.y -= falls * _Speed + .05 * sin(swing * 2);
                place += float3(.12, 0, .08) * falls + float3(sin(swing), 0, cos(swing * .7)) * .13 * saturate(falls);

                float roll = sin(swing) * 1.1;
                float turn = swing * 1.4;
                float3 along = float3(cos(turn), 0, sin(turn));
                float3 across = float3(-sin(turn) * cos(roll), sin(roll), cos(turn) * cos(roll));
                float size = _Size * saturate((_Round - since) * .5) * saturate(since * 4);
                place += (along * input.corner.x * .8 + across * input.corner.y) * size;
                output.positionCS = TransformObjectToHClip(place);
                // Lighter when its flat side is up
                output.color = AtNight(SRGBToLinear(input.color.rgb)) * (.7 + .6 * abs(cos(roll)));
                output.color = lerp(output.color, _CloudAir.rgb, _CloudAir.a);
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
