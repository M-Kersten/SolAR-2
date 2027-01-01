// The dust that the planets are born from: a cloud in the whole room, then a flat disk around the sun, and in the end nothing,
// because the planets have swept it up. All specks are one mesh. Where each of them is follows from its number and from what
// StarDustView sets for this moment. The glow of the planets and their tails are in the same mesh. It only adds light, so the
// player keeps seeing their own room.
Shader "SolAR/Star Dust"
{
    Properties
    {
        _Size("Size Of A Speck (metres)", Float) = .006
        _Brightness("Brightness", Range(0, 4)) = 1.6
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-10" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "StarDust.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float _Size;
                half _Brightness;
            CBUFFER_END

            // The kinds of things in the mesh
            #define SPECK 0
            #define PLANET 1
            #define SUN 2
            #define TAIL 3
            /// Dust that belongs to none of the eight planets
            #define NO_PLANET 8

            /// Of the dust that belongs to no planet, in metres from the sun
            static const float2 Edges = float2(.42, 4.4);
            /// Around a hand the dust moves aside, in metres
            static const float HandReach = .24;
            static const float HandPush = .13;
            /// The glow of a planet hangs so far in front of its middle, in metres
            static const float InFront = .11;
            /// Smaller than a pixel a speck would flicker. At a metre from the eyes, in metres
            static const float SmallestSize = .0011;

            float4 _Hands[2];

            struct Attributes
            {
                /// The corner of the square, and what kind of thing it is
                float4 positionOS : POSITION;
                /// The number of the speck or the size of the planet, which planet, and how far along the tail
                float3 which : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half3 light : TEXCOORD1;
                /// How much of the light is in the glow, and not in the bright middle
                half softness : TEXCOORD2;
                /// How large the ball of a planet is in the square, and how much it still glows
                half2 ember : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float4 Chances(float seed)
            {
                return frac(sin(seed * float4(127.1, 311.7, 74.7, 269.5) + 1.7) * 43758.5453);
            }

            /// @param light How bright this speck is, and in what color
            float3 PlaceSpeck(float seed, int planet, out half3 light, out float size)
            {
                float4 chance = Chances(seed);
                float4 other = Chances(seed + 5.3);
                bool isFree = planet == NO_PLANET;

                // In the disk
                float start = chance.y * Round;
                float radius, turn;
                if (isFree)
                {
                    radius = lerp(Edges.x, Edges.y, sqrt(chance.x));
                    turn = _Turned * pow(radius, -.9);
                }
                else
                {
                    radius = _Rings[planet].x + (chance.x + other.x - 1) * lerp(.40, .10, _Dust.z);
                    turn = _Rings[planet].w;
                }
                float angle = start + turn;
                float height = (chance.z + other.z - 1) * (.02 + .035 * radius);
                float discRadius = radius;

                // Before that it is somewhere in the room. What is close to the sun falls first, down or up more than inwards
                float fallen = saturate(_Dust.x * 1.6 - .6 * other.y);
                fallen *= fallen * (3 - 2 * fallen);
                radius = lerp(lerp(.6, 4.8, sqrt(other.y)), radius, fallen);
                height = lerp(lerp(-1.3, 1.9, chance.w), height, 1 - (1 - fallen) * (1 - fallen));
                angle += (1 - fallen) * (other.w - .5) * 1.4;

                light = 0;
                size = 1;
                if (!isFree)
                {
                    float caught = SweptBy(planet, start);
                    float3 place = _Planets[planet].xyz;
                    float toPlanet = (frac((atan2(place.x, place.z) - angle) / Round + .5) - .5) * Round;
                    angle += toPlanet * caught * caught;
                    radius = lerp(radius, _Rings[planet].x, caught);
                    height *= 1 - caught;
                    size = 1 - caught * caught;
                    light += Fire * caught * .8;
                }

                // What nobody took is blown away by the wind of the sun
                radius += _Dust.w * _Dust.w * (1 + 3.5 * chance.w);
                height += _Dust.w * (chance.z - .5) * .6;

                float3 position = OnOrbit(angle, radius, height);
                if (!isFree)
                    position.y += dot(_Tilts[planet].xy, position.xz);

                // The light of the sun goes through it once
                half lit = saturate((_Shine.x - radius) / .35);
                half twinkle = .55 + .45 * sin(_Time.y * (1.5 + 5 * other.w) + chance.z * Round);
                light += lerp(DarkDust * .55, DustColor(discRadius) * (.45 + .75 * Arms(angle, discRadius)), lit);
                light += FirstLight * Crest(radius);
                light *= twinkle * saturate(_Dust.y * 2 - other.w) * (1 - _Dust.w) * _Brightness;

                // A few specks are a lot larger than the rest
                float large = other.w * other.w;
                size *= _Size * (.65 + 1.7 * large * large);
                return position;
            }

            /// The dust makes room for the hands of the player, and lights up there
            float3 MakeRoom(float3 position, inout half3 light)
            {
                for (int i = 0; i < 2; i++)
                {
                    float3 away = position - _Hands[i].xyz;
                    float distance = max(length(away), .01);
                    float near = _Hands[i].w * exp(-distance * distance / (HandReach * HandReach));
                    position += (away / distance * HandPush + cross(float3(0, 1, 0), away) * .5) * near;
                    light *= 1 + near * 1.6;
                }
                return position;
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                int kind = (int)(input.positionOS.z + .5);
                int planet = (int)(input.which.y + .5);
                float2 corner = input.positionOS.xy;
                float scale = length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20));
                float3 middle = TransformObjectToWorld(float3(0, 0, 0));
                half3 light;
                float size;
                float3 position;
                output.softness = 0;
                output.ember = 0;

                if (kind == SPECK)
                {
                    position = TransformObjectToWorld(PlaceSpeck(input.which.x, planet, light, size));
                    position = MakeRoom(position, light);
                    light *= NotTooClose(position, .14, .5);
                }
                else if (kind == PLANET)
                {
                    // It is born white, turns red, and then its edge is the last thing that glows
                    half heat = _Tilts[planet].z;
                    half white = saturate(heat * 2 - .5);
                    position = TransformObjectToWorld(_Planets[planet].xyz);
                    light = lerp(Fire, 1, heat * heat) * white;
                    // As large as PlanetOrbit makes it
                    float ball = input.which.x * lerp(.3, 1, _Planets[planet].w) * NotTooClose(position, .3, .9);
                    // Close by it would be in front of everything
                    size = max((.09 + .13 * heat) * NotTooClose(position, .2, 1.7), ball * 2);
                    float away = distance(GetCameraPositionWS(), position) / scale;
                    // Most of all when the sun is behind it
                    half dark = .5 + .5 * dot(normalize(position - middle), normalize(GetCameraPositionWS() - position));
                    output.ember.x = ball / sqrt(max(away * away - ball * ball, .001)) * (away - InFront) / size;
                    output.ember.y = saturate(heat * 8) * (1 - white) * lerp(.25, 1, dark * dark);
                    output.softness = .45;
                }
                else if (kind == SUN)
                {
                    position = middle;
                    light = FirstLight * _Shine.w;
                    size = _Shine.z;
                    output.softness = .6;
                }
                else
                {
                    float along = input.which.z;
                    float3 place = _Planets[planet].xyz;
                    float angle = atan2(place.x, place.z) + along * _Tilts[planet].w;
                    position = OnOrbit(angle, _Rings[planet].x, 0);
                    position.y += dot(_Tilts[planet].xy, position.xz);
                    position = TransformObjectToWorld(position);
                    half left = (1 - along) * (1 - along);
                    light = lerp(DustColor(_Rings[planet].x), 1, left * .6) * left * saturate(_Tilts[planet].w * .9) * NotTooClose(position, .14, .6);
                    size = .024 * (1 - .75 * along);
                }

                float3 toCamera = GetCameraPositionWS() - position;
                float distance = length(toCamera);
                toCamera /= distance;
                size *= scale;
                if (kind == SPECK)
                {
                    float smallest = distance * SmallestSize;
                    light *= saturate(size / smallest);
                    size = max(size, smallest);
                }

                if (kind == TAIL)
                {
                    float3 ahead = normalize(cross(position - middle, float3(0, 1, 0)));
                    position += normalize(cross(ahead, toCamera)) * corner.x * size;
                }
                else
                {
                    float3 right = normalize(cross(float3(0, 1, 0), toCamera));
                    position += (right * corner.x + cross(toCamera, right) * corner.y) * size;
                    // In front of the ball that it glows around
                    if (kind == PLANET)
                        position += toCamera * InFront * scale;
                }

                output.positionCS = TransformWorldToHClip(position);
                output.fromMiddle = kind == TAIL ? float2(corner.x, 0) : corner;
                output.light = light;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half fromMiddle = length(input.fromMiddle);
                half away = saturate(1 - fromMiddle * fromMiddle);
                half glow = away * away;
                half middle = glow * glow;
                middle *= middle;
                half3 light = input.light * (middle * 1.3 + glow * glow * lerp(.2, .8, input.softness));

                half edge = input.ember.x;
                half outside = saturate((1 - fromMiddle) / max(1 - edge, .01));
                half inside = saturate(1 - (edge - fromMiddle) / max(edge * .6, .01));
                half ember = fromMiddle > edge ? outside * outside * outside : lerp(.3, 1, inside * inside);
                return half4(light + Fire * ember * input.ember.y, 0);
            }
            ENDHLSL
        }
    }
}
