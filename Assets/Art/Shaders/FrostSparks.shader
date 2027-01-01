// Crystals of metal in the frost on a mountain. Each lies on the rock at a fixed place and shines when it reflects the light to the player,
// so they light up and go out when the head moves. They are small squares with a place of their own: both eyes see the same ones.
// All of them are one mesh, and everything happens per corner.
Shader "SolAR/Frost Sparks"
{
    Properties
    {
        [HDR] _Color("Color", Color) = (1, .9, .7, 1)
        _Toward("Direction Of The Light", Vector) = (-.4, .88, .23, 0)
        _Narrow("How Seldom One Shines", Float) = 260
        _Size("Size At One Metre (metres)", Float) = .0026
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+10" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "MoltenLake.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float4 _Toward;
                float _Narrow;
                float _Size;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// The way that the crystal faces
                float3 normalOS : NORMAL;
                /// The corner, and two chances
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                float3 toPlayer = BetweenTheEyes() - position;
                float away = max(length(toPlayer), .01);
                float3 view = toPlayer / away;
                float3 facing = TransformObjectToWorldDir(input.normalOS);
                // A crystal shines a bit longer than a mirror would, and it turns a hair with the heat, so also for a head that is quite still
                float turn = _Time.y * (.10 + .12 * input.corner.z) + input.corner.w * TWO_PI;
                facing = normalize(facing + .05 * float3(sin(turn), 0, cos(turn * 1.3)));
                float shine = pow(saturate(dot(facing, normalize(view + TransformObjectToWorldDir(_Toward.xyz)))), _Narrow);

                float3 right = normalize(cross(float3(0, 1, 0), view) + float3(1e-4, 0, 0));
                float3 up = cross(view, right);
                // What doesn't shine has no size, so it is not drawn
                float size = _Size * away * (.6 + .8 * input.corner.z) * smoothstep(.02, .3, shine);
                output.positionCS = TransformWorldToHClip(position + (right * input.corner.x + up * input.corner.y) * size + view * .02);
                output.fromMiddle = input.corner.xy;
                output.light = shine;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half2 side = abs(input.fromMiddle);
                half middle = saturate(1 - dot(side, side) * 5);
                // Four short points, like a star of ice
                half points = saturate(1 - (side.x * side.y) * 60 - (side.x + side.y) * .9h);
                return half4(_Color.rgb * (input.light * (middle + .5h * points)), 0);
            }
            ENDHLSL
        }
    }
}
