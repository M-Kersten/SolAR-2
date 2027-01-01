// The far layer of a painted place, as a skybox: everything that is too far away to move when the player leans.
Shader "SolAR/Painted Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Header(Clouds)]
        [Toggle(_WIND)] _HasWind("They stream", Float) = 0
        [NoScaleOffset] _Wind("Wind (red = right, green = up)", 2D) = "grey" {}
        _WindReach("Reach (parts of the picture)", Float) = .007
        _WindRound("Round (seconds)", Float) = 26
        [Header(Lightning)]
        [Toggle(_LIGHTNING)] _HasLightning("It lights up the clouds", Float) = 0
        [NoScaleOffset] _Strikes("Four strikes (RGBA)", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Shadow that moves)]
        [Toggle(_SUNLIGHT)] _HasSunlight("The sun comes and goes", Float) = 0
        [NoScaleOffset] _Sunlight("Sunlight (alpha = when)", 2D) = "black" {}
        [Header(Evening that becomes night)]
        [Toggle(_NIGHT)] _HasNight("It gets dark", Float) = 0
        [NoScaleOffset] _NightSky("Sky at night (alpha = where there is sky)", 2D) = "black" {}
        [Header(Sun that comes up)]
        [Toggle(_SUNRISE)] _HasSunrise("It comes up over the painting, on a world without air", Float) = 0
        [NoScaleOffset] _Morning("Height of the first light (R), how much at once (G), night (B)", 2D) = "black" {}
        [Header(Fire of a rocket)]
        [Toggle(_FIRE)] _HasFire("It lights up the air", Float) = 0
        _FireAirColor("Color", Vector) = (.80, .33, .10, 0)
        [Header(Under water)]
        [Toggle(_RIPPLE)] _HasRipple("The surface of the water moves, high above", Float) = 0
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
            #pragma shader_feature_local_fragment _WIND
            #pragma shader_feature_local_fragment _ _LIGHTNING _SUNLIGHT _NIGHT _SUNRISE
            #pragma shader_feature_local_fragment _FIRE
            #pragma shader_feature_local_fragment _RIPPLE
            #include "PaintedSky.hlsl"

            /// How far the place is turned to face the player, in radians. A skybox has no transform. Set by PaintedPlaceView.
            float _PaintingTurn;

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
                // Behind everything. For a camera with a projection of its own, like the one of Juno, Unity puts it a few
                // metres away, and then it hides the clouds
                output.positionCS.z = UNITY_RAW_FAR_CLIP_VALUE * output.positionCS.w;
                float turnSine, turnCosine;
                sincos(_PaintingTurn, turnSine, turnCosine);
                float3 direction = input.positionOS.xyz;
                output.fromPainter = float3(direction.x * turnCosine - direction.z * turnSine, direction.y, direction.x * turnSine + direction.z * turnCosine);
                return output;
            }

            #if defined(_RIPPLE)
            /// The surface is flat, so what is nearly level is far away on it. Its waves get smaller and slower there
            float3 Ripple(float3 direction)
            {
                direction = normalize(direction);
                float2 place = direction.xz / max(direction.y, .3);
                float time = _Time.y;
                float2 slope = float2(sin(place.x * 7.3 + time * .9) + sin(place.y * 5.1 - time * .7) + .6 * sin(dot(place, float2(11, 9)) + time * 1.3),
                                      sin(place.y * 6.7 + time * .8) + sin(place.x * 5.9 - time * .6) + .6 * sin(dot(place, float2(-9, 12)) - time * 1.2));
                direction.xz += slope * (.013 * smoothstep(.45, .8, direction.y));
                return direction;
            }
            #endif

            half4 Fragment(Varyings input) : SV_Target
            {
                #if defined(_RIPPLE)
                input.fromPainter = Ripple(input.fromPainter);
                #endif
                return half4(SamplePaintedSky(input.fromPainter, input.positionCS.xy), 1);
            }
            ENDHLSL
        }
    }
}
