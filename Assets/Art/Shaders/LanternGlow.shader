// The light around the four lanterns of a deck: a soft spot at each of them that turns to the player. All four are one mesh. The corners of a
// square are in the same place, and get apart here. The flame itself is in Prop.shader, behind its glass.
Shader "SolAR/Lantern Glow"
{
    Properties
    {
        [MainColor] _BaseColor("Color", Color) = (1, .56, .22, 1)
        _Reach("How far it reaches (metres), and in the clouds", Vector) = (.17, .5, 0, 0)
        _Bright("How bright close to the flame, and further away", Vector) = (.34, .16, 0, 0)
    }

    SubShader
    {
        // After the clouds that the deck sails through
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+10" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "LanternLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                float4 _Reach;
                half4 _Bright;
            CBUFFER_END

            /// It counts as so much closer than the flame, or its own lantern would cut it. In metres
            static const float Before = .12;

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// The corner of the square, from -1 to 1, and which lantern
                float3 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                nointerpolation half strength : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes, so both eyes see the same light
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 middle = TransformObjectToWorld(input.positionOS.xyz);
                float3 toPlayer = normalize(PlayerPosition() - middle);
                float3 right = normalize(cross(float3(0, 1, 0), toPlayer));
                float3 up = cross(toPlayer, right);
                half strength = _Lanterns[(int)(input.corner.z + .5)];
                float reach = lerp(_Reach.x, _Reach.y, saturate(_LanternWind.w)) * (strength > 0);
                float3 position = middle + (right * input.corner.x + up * input.corner.y) * reach;
                float4 closer = TransformWorldToHClip(position + toPlayer * Before);
                output.positionCS = TransformWorldToHClip(position);
                output.positionCS.z = closer.z / closer.w * output.positionCS.w;
                output.fromMiddle = input.corner.xy;
                output.strength = strength;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half squared = dot(input.fromMiddle, input.fromMiddle);
                half edge = saturate(1 - squared);
                half light = edge * edge * (_Bright.y + _Bright.x * exp(-9 * squared));
                return half4(_BaseColor.rgb * (light * input.strength), 0);
            }
            ENDHLSL
        }
    }
}
