// Stones of a ring that go past the deck. All of them are one mesh. Each has its own place in a box, moves along the X axis of the object and turns
// around its own axis. At the ends of the box they grow and shrink, so nobody sees them come. Everything happens per corner.
Shader "SolAR/Ring Stones"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map of a stone (360 x 180 degrees)", 2D) = "grey" {}
        _Color("Color of the dark ones", Color) = (.34, .325, .31, 1)
        _IceColor("Color of the ones with ice", Color) = (1.1, 1.17, 1.22, 1)
        _Length("Length of the box (metres)", Float) = 44
        _Speed("Metres in a second", Float) = .16
        _Ends("Part of the box where they grow and shrink", Range(.01, .5)) = .16
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        _Dark("Light on the side away from the Sun", Range(0, .3)) = .035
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
            #include "Painting.hlsl"

            half3 _Color;
            half3 _IceColor;
            float _Length;
            float _Speed;
            float _Ends;
            half _Dark;
            float3 _Sun;

            struct Attributes
            {
                /// On a stone of 1 metre around its own middle
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// The middle of the stone (metres), and its size (W)
                float4 stone : TEXCOORD0;
                /// The axis that it turns around, and degrees in a second (W)
                float4 spin : TEXCOORD1;
                /// How fast it goes, compared to the others (X), and how much ice there is on it (Y)
                float2 kind : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 normal : TEXCOORD1;
                half ice : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Turn(float3 arm, float3 axis, float angle)
            {
                float sine, cosine;
                sincos(angle, sine, cosine);
                return arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float part = frac(input.stone.x / _Length + .5 + _Time.y * _Speed * input.kind.x / _Length);
                float grown = smoothstep(0, _Ends, min(part, 1 - part));
                float angle = frac(_Time.y * input.spin.w / 360) * TWO_PI;
                float3 middle = float3((part - .5) * _Length, input.stone.yz);
                float3 position = middle + Turn(input.positionOS.xyz, input.spin.xyz, angle) * (input.stone.w * grown);
                output.positionCS = TransformObjectToHClip(position);
                output.place = input.positionOS.xyz;
                output.normal = Turn(input.normalOS, input.spin.xyz, angle);
                output.ice = input.kind.y;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 map = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, PlaceInPainting(input.place) * float2(1, 1)).rgb;
                // Its own small dents make its light uneven
                half dent = (map.g - .13h) * 1.6h;
                half light = saturate(dot(normalize(input.normal), _Sun) + dent);
                half3 color = map * lerp(_Color, _IceColor, saturate(input.ice + dent * 2)) * 4;
                return half4(color * (_Dark + light * 1.5h), 1);
            }
            ENDHLSL
        }
    }
}
