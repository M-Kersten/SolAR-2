// Painted Sky for the middle of a thunderstorm: lightning lights up the clouds, and when the light comes from behind the player, their shadow stands on
// those clouds. CloudShadowView draws that shadow.
Shader "SolAR/Giant Sky"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [Header(Lightning)]
        [NoScaleOffset] _Strikes("Four strikes (RGBA). Blue comes from behind the player", 2D) = "black" {}
        _StrikeColor("Color", Vector) = (2, 2, 2.9, 0)
        [Header(Shadow)]
        [NoScaleOffset] _Away("How far the clouds are (root, 1 = 160 metres)", 2D) = "white" {}
        _Shade("How dark it is", Range(0, 1)) = .93
        _Ring("Colors around the head", Range(0, 2)) = .9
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
            #include "ModelSun.hlsl"

            static const float FarthestCloud = 160;

            TEXTURE2D(_Away);
            SAMPLER(sampler_Away);
            /// What the lamp sees. Set by CloudShadowView, and so is everything below
            TEXTURE2D(_GiantShadow);
            float4x4 _GiantToLamp;
            float _GiantWide;
            /// Where the lamp is, and in W how blurred its picture is, in parts of it
            float4 _GiantLamp;
            /// The light of the lamp. Lightning comes on top of that. W is how much there is of the colors around the head, from 0 to 1
            half4 _GiantLight;
            half _Shade;
            half _Ring;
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
                float3 fromPainter : TEXCOORD0;
                float3 direction : TEXCOORD1;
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
                output.direction = input.positionOS.xyz;
                output.fromPainter = float3(output.direction.x * turnCosine - output.direction.z * turnSine, output.direction.y, output.direction.x * turnSine + output.direction.z * turnCosine);
                return output;
            }

            half ShadeAt(float2 place)
            {
                return SAMPLE_TEXTURE2D_LOD(_GiantShadow, sampler_LinearClamp, place, 0).r;
            }

            /// From 0 to 1: how much of the light the player and the robot take away there. The painting has no depth, so both eyes see the same
            half Shadow(float3 direction, float2 onPainting, float3 eyes)
            {
                float away = SAMPLE_TEXTURE2D_LOD(_Away, sampler_Away, onPainting, 0).r;
                float3 fromLamp = mul(_GiantToLamp, float4(eyes + direction * (away * away * FarthestCloud), 1)).xyz;
                float2 place = fromLamp.xy / max(fromLamp.z, .01) / _GiantWide;
                if (fromLamp.z <= 0 || max(abs(place.x), abs(place.y)) > .97)
                    return 0;

                place = place * .5 + .5;
                float soft = _GiantLamp.w;
                half shade = ShadeAt(place) * 2;
                shade += ShadeAt(place + float2(soft, soft * .4)) + ShadeAt(place + float2(-soft * .4, soft)) + ShadeAt(place - float2(soft, soft * .4)) + ShadeAt(place + float2(soft * .4, -soft));
                return shade / 6;
            }

            /// Drops of a cloud send some light straight back, and each color a bit differently. So on Earth there are colors around the shadow of a head
            half3 RingAt(float3 direction, float3 eyes)
            {
                float around = length(direction - normalize(eyes - _GiantLamp.xyz));
                float3 first = (around - float3(.135, .118, .102)) / .013;
                float3 second = (around - float3(.232, .208, .184)) / .017;
                return exp(-first * first) + .38 * exp(-second * second);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = PlaceInPainting(input.fromPainter);
                half3 color = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place).rgb;
                half4 light = _StrikeLight;
                half lamp = dot(_GiantLight.rgb, 1);
                // Most of the time it is dark, and then there is nothing to look up
                UNITY_BRANCH
                if (dot(light, 1) + lamp > 0)
                {
                    // The picture has the square root, which leaves more steps for faint light
                    half4 strikes = SAMPLE_TEXTURE2D(_Strikes, sampler_Strikes, place);
                    strikes *= strikes;
                    half3 ring = 0;
                    UNITY_BRANCH
                    if (light.b + lamp > 0)
                    {
                        float3 direction = normalize(input.direction);
                        float3 eyes = BetweenTheEyes();
                        half shadow = Shadow(direction, place, eyes);
                        strikes.b *= 1 - _Shade * shadow;
                        // No light falls on the drops in the shadow, so there are no colors either
                        ring = RingAt(direction, eyes) * (_Ring * _GiantLight.w * (1 - shadow));
                    }

                    color += dot(strikes, light) * _StrikeColor + strikes.b * _GiantLight.rgb * (1 + ring);
                }

                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
