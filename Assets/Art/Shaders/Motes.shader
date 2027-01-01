// What hangs in the air of a place: snow, dust, seeds of grass, plankton or bits of ice. Air that has nothing in it looks like no air at all,
// and nothing shows two eyes better how deep a place is than something small that floats in it.
// All motes are one mesh of small squares. Each has its own place in a box, and that box goes along with the player: a mote that leaves it on
// one side comes back on the other. In the world they only move with the wind. Everything happens per corner, so it costs next to nothing.
Shader "SolAR/Motes"
{
    Properties
    {
        [HDR] _Color("Color", Color) = (1, 1, 1, 1)
        _Cover("Covers What Is Behind It", Range(0, 1)) = .5
        _Share("How Many Of Them There Are", Range(0, 1)) = 1
        _Box("Size Of The Box (metres)", Vector) = (7, 4.5, 7, 0)
        _Lift("Middle Of The Box Above The Eyes (metres)", Float) = 0
        _Wind("Wind (metres per second)", Vector) = (.05, -.02, .03, 0)
        _Swirl("Swirl: How Far, How Fast, How Different", Vector) = (.12, .5, 1, 0)
        _Size("Smallest And Largest (metres)", Vector) = (.002, .007, 0, 0)
        _Hollow("Bubble Instead Of A Speck", Range(0, 1)) = 0
        _Twinkle("Twinkle: How Much, How Fast", Vector) = (.3, 1.5, 0, 0)
        [Header(Light)]
        _Toward("Direction Of The Light In This Place (XYZ), How Much Brighter There (W)", Vector) = (0, 1, 0, 0)
        _Narrow("Around That Light: 1 Wide, 16 Narrow", Range(1, 16)) = 4
        [HDR] _Lamps("Light Of The Lanterns, Around The Origin Of This Object", Color) = (0, 0, 0, 1)
        _LampReach("How Far That Reaches (metres)", Float) = 3
        _Floor("Lowest (metres above the origin of this object)", Float) = -50
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "SeaLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _Lamps;
                float4 _Box;
                float4 _Wind;
                float4 _Swirl;
                float4 _Size;
                float4 _Twinkle;
                float4 _Toward;
                float _Lift;
                float _Floor;
                float _LampReach;
                half _Share;
                half _Cover;
                half _Hollow;
                half _Narrow;
            CBUFFER_END

            /// Light that comes and goes: lightning, northern lights, the fire of a rocket. The same as for all props
            half4 _PassingLight;
            /// The blue evening on Mars, see Gale.hlsl. 0 everywhere else
            half _Evening;

            /// Never right in front of an eye: from here to there they fade away, in metres
            static const float2 TooClose = float2(.35, .8);
            /// The part of the box at its sides where they come and go
            static const float Edge = .14;
            /// Smaller than a pixel they would flicker. At a metre from the eyes, in metres
            static const float SmallestSize = .0008;

            struct Attributes
            {
                /// The place in the box, from 0 to 1
                float4 positionOS : POSITION;
                /// The corner of the square, and two chances
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half4 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes. With a box around each eye apart, the two eyes would see different motes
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

                float3 player = PlayerPosition();
                float3 middle = player + float3(0, _Lift, 0);
                float2 chance = input.corner.zw;

                // The place in the box runs back as fast as the box moves, so in the world it stays where it is
                float3 place = frac(input.positionOS.xyz + frac(_Wind.xyz * _Time.y / _Box.xyz) - middle / _Box.xyz + .5);
                float3 position = middle + (place - .5) * _Box.xyz;

                float3 phase = float3(chance.x, chance.y, chance.x + chance.y) * TWO_PI;
                float3 pace = _Swirl.y * (1 + _Swirl.z * (float3(chance.y, chance.x, 1 - chance.y) - .5));
                position += _Swirl.x * float3(sin(_Time.y * pace.x + phase.x), .6 * sin(_Time.y * pace.y * .83 + phase.y), cos(_Time.y * pace.z * 1.13 + phase.z));

                float3 toPlayer = player - position;
                float away = max(length(toPlayer), .01);
                float3 view = toPlayer / away;
                float3 right = normalize(cross(float3(0, 1, 0), view) + float3(1e-4, 0, 0));
                float3 up = cross(view, right);

                // Most are small, a few are large
                float wanted = lerp(_Size.x, _Size.y, chance.y * chance.y * chance.y);
                float size = max(wanted, SmallestSize * away);
                // The ones that are too many have no size, and what has no size is not drawn
                size *= frac(chance.x * 7.31 + chance.y) < _Share;
                output.positionCS = TransformWorldToHClip(position + (right * input.corner.x + up * input.corner.y) * size);
                output.fromMiddle = input.corner.xy;

                float3 side = saturate(min(place, 1 - place) / Edge);
                half seen = side.x * side.y * side.z * smoothstep(TooClose.x, TooClose.y, away);
                float3 fromOrigin = position - float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
                seen *= saturate((fromOrigin.y - _Floor) * 12);
                // Drawn larger than it is, it has to be as much thinner
                seen *= (wanted * wanted) / max(size * size, 1e-9);
                seen *= 1 - _Twinkle.x * (.5 + .5 * sin(_Time.y * _Twinkle.y * (.6 + chance.x) + phase.y * 7));

                // Dust between you and the lamp lights up most
                half ahead = saturate(dot(-view, TransformObjectToWorldDir(_Toward.xyz)));
                half lamps = saturate(1 - length(fromOrigin) / _LampReach);
                half3 light = _Color.rgb * (1 + _Toward.w * pow(ahead, _Narrow)) + _Lamps.rgb * (lamps * lamps) + _PassingLight.rgb * .5h;
                light *= lerp(1, half3(.34, .47, .66), _Evening);
                UNITY_BRANCH
                if (_MirrorPlace.w > 0)
                    light += _Color.rgb * LampInSea(position) * 2;
                output.light = half4(light, _Cover) * (seen * _Color.a);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half fromMiddle = dot(input.fromMiddle, input.fromMiddle);
                half speck = saturate(1 - fromMiddle);
                speck *= speck;
                // A bubble is bright at its edge, and has a small highlight at the top
                half bubble = saturate(1 - abs(fromMiddle - .7h) * 4) * .7h + saturate(1 - dot(input.fromMiddle - float2(-.3, .35), input.fromMiddle - float2(-.3, .35)) * 14);
                return input.light * lerp(speck, bubble, _Hollow);
            }
            ENDHLSL
        }
    }
}
