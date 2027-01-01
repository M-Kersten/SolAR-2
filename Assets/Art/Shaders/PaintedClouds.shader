// Painted clouds around the player, laid over a sheet that is as far away as the clouds are. The origin of the sheet is the
// point that the picture was painted from. Thick clouds use it solid, so nothing behind them is drawn. The edges are see-through.
Shader "SolAR/Painted Clouds"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Toggle(_EDGE)] _IsEdge("See-through", Float) = 0
        [NoScaleOffset] _Cover("How thick the clouds are (red)", 2D) = "white" {}
        [Header(Drifting past)]
        _Drift("Metres in one round", Vector) = (.7, 0, 0, 0)
        _DriftRound("Round (seconds)", Float) = 20
        // Two sheets that lie through each other show the squares they are made of. This only changes which one is in front
        _InFront("Metres, and how much of the distance counts nearer than that and further than that", Vector) = (0, 1, 1, 0)
        [Toggle(_STILL)] _IsStill("Its picture stands still on it", Float) = 0
        _Swing("Then: how far it sways (metres), and to and fro in how many seconds", Vector) = (0, 0, 0, 50)
        [Header(The planet under the deck)]
        [Toggle(_PLANET)] _IsPlanet("A curved sheet that turns, instead of drifting", Float) = 0
        _Middle("Middle of the planet, seen from the eyes (metres)", Vector) = (0, -1000, 0, 0)
        _Axis("Axis: the clouds go round it like a right hand screw", Vector) = (1, 0, 0, 0)
        _Turn("Degrees in one round", Float) = 1
        [Header(Lightning)]
        [Toggle(_LIGHTNING)] _HasLightning("It lights up the clouds", Float) = 0
        [NoScaleOffset] _Strikes("Four strikes (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Shadow that moves)]
        [Toggle(_SUNLIGHT)] _HasSunlight("The sun comes and goes", Float) = 0
        [NoScaleOffset] _Sunlight("Sunlight (alpha = when)", 2D) = "black" {}
        [Header(Shade of higher clouds that slides over these)]
        [Toggle(_SHADE)] _HasShade("There are higher clouds", Float) = 0
        _Shade("How dark, metres from one to the next, metres per second", Vector) = (.5, 9, .4, 0)
        _ShadeColor("What is left of the light in the shade", Vector) = (.5, .47, .5, 0)
        _ShadeSun("Where the sun is", Vector) = (0, 1, 0, 0)
        [Header(The deck)]
        [Toggle(_DECK)] _HasDeck("Gets the shadow of the deck, and the light of its lanterns", Float) = 0
        _LanternStrength("How bright those make the clouds", Float) = 5
        [HideInInspector] _Source("Source", Float) = 1
        [HideInInspector] _Target("Target", Float) = 0
        [HideInInspector] _Depth("Depth", Float) = 1
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_Source] [_Target]
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite [_Depth]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _EDGE
            #pragma shader_feature_local_fragment _ _LIGHTNING _SUNLIGHT
            #pragma shader_feature_local _STILL
            #pragma shader_feature_local_vertex _PLANET
            #pragma shader_feature_local _SHADE
            #pragma shader_feature_local _DECK
            #include "Painting.hlsl"
            #include "LanternLight.hlsl"

            TEXTURE2D(_Cover);
            SAMPLER(sampler_Cover);
            float3 _Drift;
            float _DriftRound;
            half _LanternStrength;
            float4 _Swing;
            float3 _InFront;
            float3 _Middle;
            float3 _Axis;
            float _Turn;
            float4 _Shade;
            half3 _ShadeColor;
            float3 _ShadeSun;

            // Set by DeckShadeView, in the world
            /// The middle of the floor of the deck (XYZ), and how dark its shadow is (W)
            float4 _DeckShade;
            /// Between the eyes of the player
            float4 _PlayerShade;
            /// The direction of the sun
            float4 _DeckSun;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// The place in the painting of the first copy, and of the second one
                float3 fromPainter : TEXCOORD0;
                #if !defined(_STILL)
                float3 fromPainterToo : TEXCOORD3;
                #endif
                #if defined(_SHADE)
                half shade : TEXCOORD4;
                #endif
                #if defined(_DECK)
                float3 positionWS : TEXCOORD1;
                half3 lanterns : TEXCOORD2;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// Where the cloud comes from that is here now
            /// @param part Of the round, from -.5 to .5
            float3 Origin(float3 position, float part)
            {
                #if defined(_PLANET)
                // Around the axis of the planet, so the bands stay where they are, and so does its edge against the stars
                float3 arm = position - _Middle;
                float sine, cosine;
                sincos(-part * _Turn * (PI / 180), sine, cosine);
                return _Middle + arm * cosine + cross(_Axis, arm) * sine + _Axis * (dot(_Axis, arm) * (1 - cosine));
                #else
                return position - _Drift * part;
                #endif
            }

            #if defined(_SHADE)
            float2 Chances(float2 cell)
            {
                return frac(sin(float2(dot(cell, float2(127.1, 311.7)), dot(cell, float2(269.5, 183.3)))) * 43758.5453);
            }

            /// Soft hills between 0 and 1
            float Hills(float2 place)
            {
                float2 cell = floor(place);
                float2 part = place - cell;
                part *= part * (3 - 2 * part);
                float low = lerp(Chances(cell).x, Chances(cell + float2(1, 0)).x, part.x);
                float high = lerp(Chances(cell + float2(0, 1)).x, Chances(cell + 1).x, part.x);
                return lerp(low, high, part.y);
            }

            /// Seen from the sun, a shadow lies in the same place on everything that is behind each other. So the clouds are laid out flat,
            /// as the sun sees them. The shade is so soft that it is enough to know it at the corners of the sheet
            half ShadeAt(float3 position)
            {
                float3 side = normalize(cross(_ShadeSun, float3(0, 1, 0)));
                float2 place = float2(dot(position, side), dot(position, cross(side, _ShadeSun)) * 1.6) / _Shade.y;
                place += float2(1, .23) * (_Time.y * _Shade.z / _Shade.y);
                float hills = Hills(place) * .66 + Hills(place * 2.3 + 17.7) * .34;
                return smoothstep(.46, .66, hills) * _Shade.x;
            }
            #endif

            /// The heads close to the deck sway to and fro as a whole, each in its own time, and their picture stays on them
            float3 Swing(float3 position)
            {
                float2 heading = normalize(position.xz + 1e-4);
                float time = _Time.y / _Swing.w * TWO_PI + dot(heading, float2(2.1, 1.3));
                return _Swing.xyz * float3(sin(time), sin(time * 1.37 + 1), cos(time * .81));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 here = input.positionOS.xyz;
                #if defined(_STILL)
                here += Swing(here);
                #endif
                output.positionCS = TransformObjectToHClip(here);
                float away = length(here);
                float counts = _InFront.x + (away - _InFront.x) * (away < _InFront.x ? _InFront.y : _InFront.z);
                // The same as another distance from the eyes, but only for the depth
                output.positionCS.z += UNITY_MATRIX_P._m23 * (away / counts - 1);
                // The clouds move in metres, not in degrees, so near ones pass faster than far ones. Two copies take turns:
                // before one is pulled too far out of shape, the other takes over, and it starts again unseen
                #if defined(_STILL)
                output.fromPainter = input.positionOS.xyz;
                #else
                float first = frac(_Time.y / _DriftRound);
                output.fromPainter = Origin(input.positionOS.xyz, first - .5);
                output.fromPainterToo = Origin(input.positionOS.xyz, frac(first + .5) - .5);
                #endif
                #if defined(_SHADE)
                output.shade = ShadeAt(input.positionOS.xyz);
                #endif
                #if defined(_DECK)
                output.positionWS = TransformObjectToWorld(here);
                // What the player sees of a cloud is turned to the deck
                output.lanterns = LanternLight(output.positionWS, -normalize(TransformObjectToWorldDir(here, false)), .3h) * _LanternStrength;
                #endif
                return output;
            }

            #if defined(_DECK)
            /// The shadow of the round deck and of the player on it. The sun is .1 degree wide at Jupiter, but the light in a cloud spreads out,
            /// so a shadow gets softer with every metre. 1.56 is the radius of the deck
            half DeckShade(float3 position)
            {
                half shade = 0;
                UNITY_BRANCH
                if (_DeckSun.y > .02 && position.y < _DeckShade.y)
                {
                    float away = (_DeckShade.y - position.y) / _DeckSun.y;
                    float soft = .12 + .012 * away;
                    shade = 1 - smoothstep(1.56 - soft, 1.56 + soft, distance(position.xz + _DeckSun.xz * away, _DeckShade.xz));
                }

                // The player is a line from the floor to the eyes, .22 m thick: how close does the way to the sun come to that?
                float2 toPlayer = _PlayerShade.xz - position.xz;
                float along = dot(toPlayer, _DeckSun.xz) / max(dot(_DeckSun.xz, _DeckSun.xz), 1e-3);
                float height = position.y + _DeckSun.y * along;
                float past = max(max(height - _PlayerShade.y, _DeckShade.y - height), 0);
                float aside = length(toPlayer - _DeckSun.xz * along);
                float softer = .10 + .012 * max(along, 0);
                half player = (1 - smoothstep(.22 - .5 * softer, .22 + softer, length(float2(aside, past)))) * step(0, along);
                return 1 - max(shade, player * .8h) * _DeckShade.w;
            }
            #endif

            half3 CloudsAt(float2 place)
            {
                return SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place).rgb;
            }

            half CoverAt(float2 place)
            {
                return SAMPLE_TEXTURE2D(_Cover, sampler_Cover, place).r;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 firstPlace = PlaceInPainting(input.fromPainter);
                #if defined(_STILL)
                #define TAKE_TURNS(look) (look(firstPlace))
                #else
                float2 secondPlace = PlaceInPainting(input.fromPainterToo);
                half swap = abs(2 * frac(_Time.y / _DriftRound) - 1);
                #define TAKE_TURNS(look) (lerp(look(firstPlace), look(secondPlace), swap))
                #endif

                half4 color = 1;
                color.rgb = TAKE_TURNS(CloudsAt);
                #if defined(_SHADE)
                color.rgb *= lerp(1, _ShadeColor, input.shade);
                #endif
                #if defined(_DECK)
                // The lanterns light up the cloud itself, so a dark cloud stays darker than a pale one
                color.rgb = color.rgb * DeckShade(input.positionWS) + sqrt(color.rgb) * input.lanterns;
                #endif
                #if defined(_LIGHTNING)
                color.rgb += TAKE_TURNS(SampleStrikes);
                #elif defined(_SUNLIGHT)
                color.rgb += TAKE_TURNS(SampleSunlight);
                #endif
                #if defined(_EDGE)
                color.a = TAKE_TURNS(CoverAt);
                #endif
                return color;
            }
            ENDHLSL
        }
    }
}
