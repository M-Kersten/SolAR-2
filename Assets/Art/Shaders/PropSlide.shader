// A slide on the screen that the guide rolls out. The sheet is a flat grid as wide as the screen: like the poster of a planet
// (see PropPoster.shader) it hangs from a rod, bows a little and ends in a bar. What is on it comes from UI Toolkit (see
// LessonPrints). It gets dark for a moment when another slide comes.
Shader "SolAR/Prop Slide"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _BaseMap("Slide", 2D) = "black" {}
        _Open("Unrolled", Range(0, 1)) = 1
        _Height("Height", Float) = .6
        _Width("Width, As Wide As The Grid", Float) = 1
        _BackColor("Back", Color) = (.851, .741, .541, 1)
        _DarkColor("Between Two Slides", Color) = (.012, .042, .046, 1)
        _Bright("Bright", Range(0, 1)) = 1
        _LowestLight("Lowest Light", Range(0, 1)) = .62

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "PropLighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _BackColor;
                half4 _DarkColor;
                half4 _KeyColor;
                half4 _SkyColor;
                half4 _GroundColor;
                half4 _SunColor;
                float _Open;
                float _Height;
                float _Width;
                half _Bright;
                half _LowestLight;
            CBUFFER_END

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            struct Attributes
            {
                float4 positionOS : POSITION; // X in metres, Y from 0 at the rod to -1 at the bar
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                half shade : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hanging() { return max(.012, _Height * _Open); }

            /// The sheet leaves the roll at the back, bows a little and ends in the bar
            float3 Bend(float x, float along)
            {
                float bow = .012 * cos(x * 3) - .004 + .003 * sin(x * 8 + along * 5);
                return float3(x, -Hanging() * along, lerp(.012 + .010 * (1 - _Open), 0, along) - _Open * sin(PI * along) * bow);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float x = input.positionOS.x, along = -input.positionOS.y;
                float3 position = Bend(x, along);
                float3 right = Bend(x + .004, along) - position;
                float3 down = Bend(x, along + .01) - position;
                output.positionWS = TransformObjectToWorld(position);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(cross(right, down));
                // What is still rolled up is the top of the slide
                output.uv = float2(.5 + x / _Width, Hanging() * (1 - along) / _Height);
                output.shade = 1 - .45 * exp(-Hanging() * along / .016); // In the shadow of the rod
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 slide = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb;
                float2 millimetres = input.uv * float2(_Width, _Height) * 1000;
                // A cloth that has been rolled up many times
                slide *= .95h + .06h * PropNoise(millimetres * .02) + .03h * PropNoise(millimetres * .9);
                slide = lerp(_DarkColor.rgb, slide, _Bright);

                float3 normal = normalize(input.normalWS);
                // Whether this is the side with the slide, no matter in which order the corners of the mesh are drawn
                bool isFront = dot(normal, GetWorldSpaceViewDir(input.positionWS)) > 0;
                PropSurface surface;
                surface.normal = isFront ? normal : -normal;
                surface.albedo = isFront ? slide : _BackColor.rgb;
                surface.occlusion = input.shade;
                surface.roughness = .9h;
                surface.metal = 0;

                PropLamps lamps;
                lamps.key = _KeyColor.rgb * input.shade;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                half3 color = PropShade(surface, input.positionWS, lamps);
                // The player has to be able to read it on the night side of a planet too
                return half4(max(color, surface.albedo * input.shade * _LowestLight * (1 - _LampsOff)), 1);
            }
            ENDHLSL
        }
    }
}
