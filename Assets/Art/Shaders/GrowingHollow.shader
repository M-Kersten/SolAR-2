// Ground that turns into gas where the sun shines on it, and slowly sinks. What is in the shadow of the player stays where it is. As long as nothing
// happens, it looks exactly like the painted ground around it (see PaintedGround.shader).
Shader "SolAR/Growing Hollow"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        _Shade("Light In A Shadow", Color) = (.14, .14, .14, 1)
        _Fresh("Ground That Comes Out, In The Sun", Color) = (.66, .665, .67, 1)
        _Depth("How Far It Sinks (metres)", Range(0, .4)) = .15
        _Edge("How Wide The Slope At Its Edge Is (metres)", Range(.02, .12)) = .115
        _Lumps("How High The Lumps On Its Floor Are, Of Its Depth", Range(0, .6)) = .26
        _Grown("How Much Time Has Passed", Range(0, 1)) = 0
        _Glow("Pointed At", Range(0, 1)) = 0
        [NoScaleOffset] _Shape("How far inside the patch (R), when it starts (G), how far from the shadow (B), lumps (A)", 2D) = "black" {}
        _Sheet("Size of that picture, as the sun sees it (metres)", Vector) = (3.2, 2.4, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+10" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Painting.hlsl"
            #include "Sunlight.hlsl"
            #include "ContactShade.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _Sheet;
                half4 _Shade;
                half4 _Fresh;
                float _Depth;
                float _Edge;
                float _Lumps;
                float _Grown;
                half _Glow;
            CBUFFER_END

            TEXTURE2D(_Shape);
            SAMPLER(sampler_Shape);

            /// In metres: what red says at most, and what blue says from the darkest to the lightest
            static const float MostInside = .125;
            static const float MostFromShadow = .25;
            /// Not everything starts at the same time. This part of the time each spot needs to sink
            static const float SinkingTime = .34;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 place : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 fromPainter : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float4 shadowPlace : TEXCOORD2;
                float2 place : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// How far the ground has sunk, in metres
            float SunkAt(float2 place)
            {
                float4 shape = SAMPLE_TEXTURE2D_LOD(_Shape, sampler_Shape, place, 0);
                float inside = min(shape.r * MostInside, (shape.b - .5) * MostFromShadow);
                float started = smoothstep(0, SinkingTime, _Grown * (1 + SinkingTime) - shape.g);
                float gone = started * smoothstep(0, _Edge, inside);
                // Not all of the rock turns into gas. The rest stays behind as rubble
                return _Depth * gone * (1 - _Lumps * shape.a * gone);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                place.y -= SunkAt(input.place);
                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.shadowPlace = ShadowPlace(output.positionWS);
                // The color of a grain goes down with it
                output.fromPainter = input.positionOS.xyz;
                output.place = input.place;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 painted = SamplePainting(input.fromPainter);
                half3 color = painted;
                float3 toSun = _MainLightPosition.xyz;
                UNITY_BRANCH
                if (_Grown > 0)
                {
                    float sunk = SunkAt(input.place);
                    // A step of a metre over the ground, in the picture: to the side, and away from the sun
                    float2 metre = float2(1 / _Sheet.x, toSun.y / _Sheet.y);
                    const float reach = .035;
                    float slopeAside = (SunkAt(input.place + float2(reach * metre.x, 0)) - sunk) / reach;
                    float slopeAway = (SunkAt(input.place + float2(0, reach * metre.y)) - sunk) / reach;
                    float flatLength = length(toSun.xz);
                    // Seen by the sun: to the side is no difference, and away from it the ground turns away or comes up
                    float facing = (toSun.y - slopeAway * flatLength) * rsqrt(1 + slopeAside * slopeAside + slopeAway * slopeAway);
                    half lit = min(saturate(facing) / toSun.y, 2);

                    // The edge, and the hill of the shadow, are high enough to throw a shadow themselves
                    float hidden = 0;
                    for (int i = 0; i < 5; i++)
                    {
                        // Small steps for the lumps, large ones for the edge
                        float away = .02 + .03 * i + .0175 * i * i;
                        float higher = sunk - SunkAt(input.place - float2(0, away * metre.y)) - away * toSun.y / flatLength;
                        hidden = max(hidden, higher);
                    }

                    lit *= 1 - smoothstep(0, .02, hidden);
                    half grain = dot(painted, half3(.3h, .59h, .11h)) * 4;
                    half lumps = SAMPLE_TEXTURE2D_LOD(_Shape, sampler_Shape, input.place, 0).a;
                    half3 ground = lerp(painted, _Fresh.rgb * (.30h + .34h * grain + .52h * lumps), smoothstep(.2, .7, sunk / _Depth));
                    color = ground * lerp(_Shade.rgb, 1, lit);
                }

                half light = SunInPlace(input.shadowPlace);
                color *= lerp(_Shade.rgb, 1, light) * ContactShade(input.positionWS) * (1 + _Glow);
                // Around the shadow of your own head every grain hides its own shadow, so there the dust is brighter
                float3 toEye = normalize(GetCameraPositionWS() - input.positionWS);
                color *= 1 + .5h * (half)exp((dot(toEye, toSun) - 1) * 500);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
