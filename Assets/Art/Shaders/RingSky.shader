// The sky behind Uranus, as a skybox: a painting with the rings of the planet in front of it. There is no mesh for the rings.
// Every pixel works out where its line of sight goes through them. The dust between them only shows with the sun behind it,
// and only in the part of the circle that the light has come to.
Shader "SolAR/Ring Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "black" {}

        [Header(Rings)]
        [NoScaleOffset] _Rings("Rings (from inside to outside. Alpha is ice)", 2D) = "black" {}
        _RingsPlace("From and to (radii of the planet)", Vector) = (1.0955, 2.4258, 0, 0)
        _Brightest("Brightest", Float) = 1.6
        [HDR] _Ice("Ice without light on it", Color) = (.034, .036, .038, 1)

        [Header(Seen from the player with the planet ahead)]
        _Middle("Middle of the planet (radii of the planet)", Vector) = (-.556, .798, 3.153, 0)
        _Pole("Pole", Vector) = (-.0074, .0892, .996, 0)

        [Header(Two faint rings far outside)]
        _InnerOne("Radius and width (radii of the planet)", Vector) = (2.633, .036, 0, 0)
        [HDR] _InnerOneColor("Color", Color) = (.105, .036, .02, 1)
        _OuterOne("Radius and width (radii of the planet)", Vector) = (3.823, .085, 0, 0)
        [HDR] _OuterOneColor("Color", Color) = (.013, .032, .052, 1)

        [Header(Set by RingLightView)]
        _LitTo("How far the light has come (rounds, clockwise from the top)", Range(-.1, 1.1)) = 0
        _Closed("The whole circle", Range(0, 1)) = 0
        _Outer("The rings outside", Range(0, 1)) = 0
        _Front("Where the most light is (rounds)", Range(0, 1)) = 0
        _FrontLight("How much of it", Range(0, 1)) = 0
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

            TEXTURE2D(_Rings);
            SAMPLER(sampler_Rings);
            float4 _RingsPlace;
            float4 _Middle;
            float4 _Pole;
            float4 _InnerOne;
            float4 _OuterOne;
            half4 _InnerOneColor;
            half4 _OuterOneColor;
            half4 _Ice;
            half _Brightest;
            half _LitTo;
            half _Closed;
            half _Outer;
            half _Front;
            half _FrontLight;
            /// How far the place is turned to face the player, in radians. A skybox has no transform. Set by PaintedPlaceView.
            float _PaintingTurn;

            /// In rounds. The light comes softly, and there is more of it around the moon that brings it
            #define SOFT_START .045
            #define SOFT_FRONT .05
            #define GLOW_WIDTH .028
            #define GLOW .7

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float3 direction = input.positionOS.xyz;
                output.fromPainter = float3(direction.x * turnCosine - direction.z * turnSine, direction.y, direction.x * turnSine + direction.z * turnCosine);
                return output;
            }

            half Bell(float away, float2 ring)
            {
                float width = (away - ring.x) / ring.y;
                return exp(-width * width);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 direction = normalize(input.fromPainter);
                half3 color = SamplePainting(direction);

                // Where this line of sight goes through the rings, seen from the middle of the planet
                float facing = dot(direction, _Pole.xyz);
                float3 spot = direction * (dot(_Middle.xyz, _Pole.xyz) / max(facing, .02)) - _Middle.xyz;
                float away = length(spot);
                float across = (away - _RingsPlace.x) / (_RingsPlace.y - _RingsPlace.x);

                // Clockwise from the top, in rounds. RingLightView does the same
                float3 right = normalize(cross(float3(0, 1, 0), _Pole.xyz));
                float3 up = cross(_Pole.xyz, right);
                float around = frac(atan2(dot(spot, right), dot(spot, up)) * INV_TWO_PI);

                // At the top `around` jumps from 1 to 0. For the size of the picture only the way across the rings counts
                half4 rings = SAMPLE_TEXTURE2D_GRAD(_Rings, sampler_Rings, float2(across, 1 - around), float2(ddx(across), 0), float2(ddy(across), 0));
                half isThere = facing > .02 ? 1 : 0;
                // Far outside, the whole picture would be in one pixel
                rings *= abs(across - .5) < .5 ? 1 : 0;

                half lit = smoothstep(_LitTo + .012, _LitTo + .012 - SOFT_FRONT, around) * smoothstep(0, SOFT_START, around);
                lit = max(lit, _Closed);
                // The shortest way around
                float toFront = (frac(around - _Front + .5) - .5) / GLOW_WIDTH;
                half glow = exp(-toFront * toFront) * _FrontLight;

                color = lerp(color, _Ice.rgb * (1 - .5 * lit), rings.a * .8 * isThere);
                color += rings.rgb * (_Brightest * (lit + glow * GLOW) * isThere);
                // The nearest one first
                color += _InnerOneColor.rgb * (Bell(away, _InnerOne.xy) * smoothstep(0, .55, _Outer) * isThere);
                color += _OuterOneColor.rgb * (Bell(away, _OuterOne.xy) * smoothstep(.4, 1, _Outer) * isThere);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
