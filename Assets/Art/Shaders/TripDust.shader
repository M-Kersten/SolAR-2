// Fine dust that streams past the player when they leave for a planet. It comes out of the direction of that planet, in a tube around the line
// to it, so nothing flies at their face. All specks are one mesh, the one of Motes.shader. Where each of them is follows from how far the player
// has "travelled", which DepartureView counts. It only adds light, so it takes nothing away from the player's own room.
Shader "SolAR/Trip Dust"
{
    Properties
    {
        [HDR] _Color("Color", Color) = (1.5, 1.36, 1.14, 1)
        _Tube("Smallest And Largest Distance From The Line To The Planet (metres)", Vector) = (.9, 2.6, 0, 0)
        _Size("Smallest And Largest Width (metres)", Vector) = (.0022, .0075, 0, 0)
        _Exposure("Length Of A Streak (seconds)", Float) = .045
        [HideInInspector] _From("Eyes Of The Player At The Start", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Goal("Planet", Vector) = (0, 0, 1, 0)
        [HideInInspector] _Stream("Travelled (metres), Speed (metres per second), Share Of The Specks, Strength", Vector) = (0, 0, 1, 0)
    }

    SubShader
    {
        // After the dark around the planet, or that would cover it
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+110" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            half4 _Color;
            float4 _Tube;
            float4 _Size;
            float4 _Stream;
            float3 _From;
            float3 _Goal;
            float _Exposure;

            /// So far ahead of the player the dust begins, and so far behind them it ends. In metres
            static const float Ahead = 5.5;
            static const float Behind = 1.6;
            /// Dust comes up out of the dark, and doesn't stop at once. In metres
            static const float2 Edge = float2(2.2, 1);
            /// Smaller than a pixel it would flicker. At a metre from the eyes, in metres
            static const float SmallestSize = .0012;

            struct Attributes
            {
                /// Three chances, spread evenly
                float4 positionOS : POSITION;
                /// The corner of the square, and two more chances
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes, so both eyes see the same streaks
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

                float3 ahead = normalize(_Goal - _From);
                float3 right = normalize(cross(float3(0, 1, 0), ahead) + float3(1e-4, 0, 0));
                float3 up = cross(ahead, right);

                // Spread evenly over the area around the line
                float angle = (input.positionOS.x + input.corner.z * .37) * TWO_PI;
                float away = sqrt(lerp(_Tube.x * _Tube.x, _Tube.y * _Tube.y, input.positionOS.y));
                float along = Ahead - frac(input.positionOS.z + input.corner.w * .29 + _Stream.x / (Ahead + Behind)) * (Ahead + Behind);
                float3 position = _From + ahead * along + (right * cos(angle) + up * sin(angle)) * away;

                float3 toPlayer = PlayerPosition() - position;
                float distance = length(toPlayer);
                float3 aside = normalize(cross(ahead, toPlayer));
                float wanted = lerp(_Size.x, _Size.y, input.corner.w * input.corner.w);
                float size = max(wanted, SmallestSize * distance);
                // The ones that are too many have no size, and what has no size is not drawn
                size *= frac(input.corner.z * 7.31 + input.corner.w) < _Stream.z;
                float streak = size + _Stream.y * _Exposure * .5 * (size > 0);
                position += aside * (input.corner.x * size) + ahead * (input.corner.y * streak);

                output.positionCS = TransformWorldToHClip(position);
                output.fromMiddle = input.corner.xy;
                half seen = saturate((Ahead - along) / Edge.x) * saturate((along + Behind) / Edge.y);
                // Drawn wider than it is, it has to be as much thinner
                seen *= wanted / max(size, 1e-6);
                output.light = _Color.rgb * (_Stream.w * seen * lerp(.35h, 1, input.corner.z));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half across = 1 - input.fromMiddle.x * input.fromMiddle.x;
                half along = 1 - input.fromMiddle.y * input.fromMiddle.y;
                return half4(input.light * (across * across * along), 0);
            }
            ENDHLSL
        }
    }
}
