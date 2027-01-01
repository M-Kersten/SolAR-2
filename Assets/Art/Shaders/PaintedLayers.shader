// Two layers of painted cloud in one solid surface: ribbons, and the haze with their shadows below them. The surface has the shape of the
// upper layer. Between the ribbons the look goes on, and the corners of the surface work out where it meets the lower layer. So the lower
// layer moves less when the player leans, both can move at their own speed, and nothing see-through has to be drawn.
// Both pictures are painted from the eyes of the player. The origin of the surface is that point, straight ahead is +Z.
Shader "SolAR/Painted Layers"
{
    Properties
    {
        [NoScaleOffset] _Painting("Lower layer (360 degrees)", 2D) = "grey" {}
        [NoScaleOffset] _Upper("Upper layer, and how thick it is (alpha)", 2D) = "black" {}
        _Down("Direction of the middle of the planet, seen from the eyes", Vector) = (0, -.978, .208, 0)
        _UpperMiddle("How far away the middle of the upper ball is (metres)", Float) = 2489.2
        _Lower("Ball of the lower layer: its radius (X), and its top below the eyes (Y), in metres", Vector) = (4103.7, 45, 0, 0)
        [Header(Wind)]
        _Axis("The clouds go round this axis like a right hand screw", Vector) = (1, 0, 0, 0)
        _Turn("Degrees in one round: upper layer (X), lower layer (Y)", Vector) = (.334, -.2, 0, 0)
        _DriftRound("Round (seconds)", Float) = 36
        [Header(A storm that you look down into)]
        _Storm("Its middle on the lower layer, seen from the eyes (XYZ), and its radius (W), in metres. No radius = no storm", Vector) = (0, -1, 0, 0)
        _StormDepth("How much deeper it is (metres)", Float) = 40
        _StormTurn("Degrees that it turns in one round", Float) = 5
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            TEXTURE2D(_Upper);
            SAMPLER(sampler_Upper);
            float2 _Lower;
            float3 _Down;
            float _UpperMiddle;
            float3 _Axis;
            float2 _Turn;
            float _DriftRound;
            float4 _Storm;
            float _StormDepth;
            float _StormTurn;

            /// The clouds beside the deck can be further away than this surface, because it only has to look large. So for the depth it is behind
            /// everything, right in front of the sky
            static const float BehindAll = 2e-6;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// The places in the paintings of the first copy, and of the second one
                float3 upper : TEXCOORD0;
                float3 lower : TEXCOORD1;
                float3 upperToo : TEXCOORD2;
                float3 lowerToo : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// Where the cloud comes from that is here now. It goes around the middle of the planet, so the horizon stays where it is
            /// @param away How far the middle of the planet is
            /// @param storm 1 in the storm: there the clouds go around its middle, and it stays in its place
            /// @param round From -.5 to .5
            float3 Origin(float3 position, float away, float turn, float storm, float round)
            {
                float3 middle = _Down * away;
                float3 arm = position - middle;
                float3 axis = _Axis;
                float degrees;
                if (storm > .5)
                {
                    axis = normalize(_Storm.xyz - _Down * (_Lower.x + _Lower.y));
                    degrees = _StormTurn * (2 * storm - 1);
                }
                else
                    degrees = turn * (1 - 2 * storm);

                float sine, cosine;
                sincos(-degrees * round * (PI / 180), sine, cosine);
                return middle + arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));
            }

            /// @param scale How much larger the lower layer is drawn than the layer of this place
            float InStorm(float3 position, float scale, float inner, float outer)
            {
                return _Storm.w > 0 ? 1 - smoothstep(inner, outer, distance(position * scale, _Storm.xyz) / _Storm.w) : 0;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 upper = input.positionOS.xyz;
                output.positionCS = TransformObjectToHClip(upper);
                #if UNITY_REVERSED_Z
                output.positionCS.z = BehindAll * output.positionCS.w;
                #else
                output.positionCS.z = (1 - BehindAll) * output.positionCS.w;
                #endif

                // The middle of the ball is kilometres below the eyes. Written like this, only metres are left where they matter
                float3 eye = TransformWorldToObject(GetCameraPositionWS());
                float3 look = normalize(upper - eye);
                float lowered = dot(eye, _Down);
                float above = _Lower.y - lowered;
                float outside = dot(eye, eye) - lowered * lowered + (2 * _Lower.x + above) * above;
                float down = (_Lower.x + _Lower.y) * dot(_Down, look) - dot(eye, look);
                // A look that goes past the ball, just above its horizon, ends where it is closest to it
                float3 lower = eye + look * (outside / max(down + sqrt(max(down * down - outside, 0)), 1e-3));

                // Down in the storm the same look ends deeper
                float storm = InStorm(lower, 1, .8, 1.35);
                lower += look * (_StormDepth * InStorm(lower, 1, .5, 1.02) / max(dot(look, _Down), .2));
                // Its white clouds hang above its edge, and turn along
                float aroundStorm = InStorm(upper, (_Lower.x + _Lower.y) / _UpperMiddle, .95, 1.6);

                // Two copies take turns: before one is pulled too far out of shape, the other takes over, and it starts again unseen
                float first = frac(_Time.y / _DriftRound) - .5;
                float second = frac(first + 1) - .5;
                float middle = _Lower.x + _Lower.y;
                output.upper = Origin(upper, _UpperMiddle, _Turn.x, aroundStorm, first);
                output.lower = Origin(lower, middle, _Turn.y, storm, first);
                output.upperToo = Origin(upper, _UpperMiddle, _Turn.x, aroundStorm, second);
                output.lowerToo = Origin(lower, middle, _Turn.y, storm, second);
                return output;
            }

            half3 LayersAt(float3 fromUpper, float3 fromLower)
            {
                half4 upper = SAMPLE_TEXTURE2D(_Upper, sampler_Upper, PlaceInPainting(fromUpper));
                return lerp(SAMPLE_TEXTURE2D(_Painting, sampler_Painting, PlaceInPainting(fromLower)).rgb, upper.rgb, upper.a);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half swap = smoothstep(.3h, .7h, abs(2 * frac(_Time.y / _DriftRound) - 1));
                // For more than half of the time there is only one copy to see. It is the same one for all pixels, so then the sums and the
                // lookups for the other one are left out
                half3 color = 0;
                UNITY_BRANCH
                if (swap < 1)
                    color += LayersAt(input.upper, input.lower) * (1 - swap);
                UNITY_BRANCH
                if (swap > 0)
                    color += LayersAt(input.upperToo, input.lowerToo) * swap;
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
