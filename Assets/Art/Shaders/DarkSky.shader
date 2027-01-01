// The sky in the shadow of Neptune. Everything in it is worked out per pixel: the black planet with a thin edge of blue air, the sun that goes behind it, and
// the rings that are only there for eyes that are used to the dark. DarkRingView says how much of it the player can see.
Shader "SolAR/Dark Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("Stars (360 degrees)", 2D) = "black" {}
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        [Header(The planet)]
        _Planet("Way To The Planet", Vector) = (0, .31, .95, 0)
        _Size("Half its width (degrees)", Float) = 11.5
        _Along("Way That The Sun Goes", Vector) = (1, 0, 0, 0)
        _Air("Air in the sunlight", Color) = (.40, .66, 1, 1)
        [Header(The rings. In radii of the planet)]
        _Pole("Pole of the rings", Vector) = (0, 1, 0, 0)
        _Middle("Way To The Middle Of The Pieces, in the plane of the rings", Vector) = (0, 0, -1, 0)
        _Pieces("Where the four pieces are (degrees)", Vector) = (-15, -5, 6, 15)
        _Lengths("Half their lengths (degrees)", Vector) = (4.4, 2.6, 1.9, .6)
        _Brightness("How bright they are", Vector) = (1, .82, .16, 0)
        _Dust("Color of the dust", Color) = (.80, .88, 1, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Background" "Queue" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);
            float4 _Planet;
            float4 _Along;
            float4 _Pole;
            float4 _Middle;
            float4 _Pieces;
            float4 _Lengths;
            half4 _Brightness;
            half4 _Air;
            half4 _Dust;
            float _Size;
            /// What the player can see: the stars, the rings, where the sun is (in radii of the planet, from its middle), and how bright that is
            float4 _DarkSight;
            /// The player points at a piece of the ring, for each of the four from 0 to 1
            half4 _DarkPieces;
            /// How far the place is turned to face the player, in radians. Set by PaintedPlaceView
            float _PaintingTurn;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 way : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                // Behind everything
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float3 way = input.positionOS.xyz;
                output.way = float3(way.x * turnCosine - way.z * turnSine, way.y, way.x * turnSine + way.z * turnCosine);
                return output;
            }

            /// A line that is never thinner than a pixel, but fainter instead
            half Line(float away, float width, float blur)
            {
                float wide = max(width, blur);
                float place = away / wide;
                return half(exp(-place * place) * (width / wide));
            }

            /// The rings, with the sun straight behind the planet
            half3 Rings(float3 way, float3 planet, float distance, half outside)
            {
                float facing = dot(way, _Pole.xyz);
                float along = distance * dot(planet, _Pole.xyz) / (abs(facing) < 1e-4 ? 1e-4 : facing);
                float3 place = way * along - planet * distance;
                float away = length(place), blur = fwidth(away) * .8;
                if (along <= 0 || away > 4)
                    return 0;

                // The far side is behind the planet, and what is right in front of it lies in its shadow
                float behind = dot(place, planet), aside = length(place - planet * behind);
                half there = behind > 0 ? outside : half(smoothstep(1, 1.12, aside));
                float3 side = cross(_Pole.xyz, _Middle.xyz);
                float turn = degrees(atan2(dot(place, side), dot(place, _Middle.xyz)));
                half2 clumps = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, float2(turn * .021, away * .4), 0).gb;

                half ring = Line(away - 2.54, .0065, blur);
                half wide = Line(away - 2.54, .0150, blur);
                half glow = half(exp(-abs(away - 2.54) / .036));
                // Every piece is full of clumps, and it ends softly
                float4 fromPiece = (turn - _Pieces) / _Lengths;
                half4 piece = half4(exp(-pow(abs(fromPiece), 3)));
                half4 light = piece * (_Brightness + .22h * _DarkPieces * step(.01h, _Brightness)) * (1 + 1.1h * _DarkPieces);
                half pieces = dot(light, 1) * (.58h + .84h * clumps.x);
                half4 around = exp(-half4(fromPiece * fromPiece) * .62h) * (light / max(piece, .001h));
                half dust = ring * .10h + wide * 1.5h * pieces + glow * .15h * dot(around, 1);
                dust += Line(away - 2.148, .0065, blur) * (.075h + .03h * clumps.y);
                dust += (.0035h + .005h * clumps.x) * half(smoothstep(2.14, 2.17, away) * smoothstep(2.34, 2.27, away)) + .012h * half(exp(-pow((away - 1.69) / .085, 2)));
                // Dust shines the most when you look towards the sun through it
                half towards = half(exp(-aside * .22) * 1.55);
                return _Dust.rgb * (dust * there * towards * half(_DarkSight.y));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float3 way = normalize(input.way), planet = normalize(_Planet.xyz);
                float size = radians(_Size), from = acos(clamp(dot(way, planet), -1, 1)) / size, blur = fwidth(from);
                half outside = half(smoothstep(1 - blur * .5, 1 + blur * .5, from));
                half3 color = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, PlaceInPainting(way)).rgb * (half(_DarkSight.x) * outside);

                // Where the sun is, and how far from there. Behind the planet it lights the air all around it, and most where it is the closest
                float3 along = normalize(_Along.xyz - planet * dot(_Along.xyz, planet));
                float3 sun = normalize(planet + along * (_DarkSight.z * tan(size)));
                float2 flat = float2(dot(way, along), dot(way, cross(planet, along))) / size;
                float toSun = length(flat / max(from, .001) - float2(sign(_DarkSight.z), 0));
                half high = half(abs(_DarkSight.z));
                half air = half(exp(-max(0, from - 1) / .017) * smoothstep(1 - .012 - blur, 1, from) + .10 * exp(-max(0, from - 1) / .09) * outside);
                half around = .10h + half(1.5 * exp(-toSun * toSun * 1.3)) * (.22h + .78h * high * high) + half(3.2 * exp(-toSun * 7)) * smoothstep(.72h, 1, high);
                // The further the light goes through the air, the bluer it is
                half3 blue = lerp(half3(.26h, .56h, 1), half3(1.05h, 1, .95h), saturate(half(exp(-toSun * 2.4)) * high));
                // The very edge is a thin light line
                blue = lerp(blue, blue * .45h + half3(.50h, .55h, .58h), half(exp(-max(0, from - 1) / .008)));
                color += _Air.rgb * blue * (air * around * half(saturate(_DarkSight.w)) * lerp(.62h, 1.5h, half(smoothstep(.45, 1, abs(_DarkSight.z)))));

                // The sun itself: from here it is a point, but one that blinds you
                float off = acos(clamp(dot(way, sun), -1, 1)) * 57.2958;
                half free = half(smoothstep(.985, 1.02, abs(_DarkSight.z)) * _DarkSight.w);
                half3 shine = half3(1, .965, .90) * half(3 * smoothstep(.30, .18, off) + 1.8 * exp(-off / .36) + .34 * exp(-off / 1.4) + .075 * exp(-off / 5.5));
                color += shine * (free * (off < .3 ? outside : lerp(.35h, 1, outside)));

                UNITY_BRANCH
                if (_DarkSight.y > 0)
                    color += Rings(way, planet, 1 / sin(size), outside);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
