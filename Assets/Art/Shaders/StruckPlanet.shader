// Young Uranus, when another world flies into it. Around the place of the hit it glows, and a wave runs over the whole planet. The object may turn:
// the Sun and the place of the hit are given as seen from the object.
Shader "SolAR/Struck Planet"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map (360 x 180 degrees)", 2D) = "grey" {}
        _Light("How bright it is", Range(0, 4)) = 1.12
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        _Hit("Where it was hit, seen from this object, and how many seconds ago (W). Below 0: never", Vector) = (0, 0, 1, -1)
        _Air("How much darker the edge is, because you look through more air", Range(0, 1)) = 1
        _AirColor("Color of the air at the edge", Color) = (.77, .88, .90, 1)
        _Glow("Pointed At", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"
            #include "Fire.hlsl"

            half _Light;
            float3 _Sun;
            float4 _Hit;
            half _Air;
            half3 _AirColor;
            half _Glow;

            /// In radii of the planet in a second, along the surface
            static const float WaveSpeed = .85;

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 view : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// How high the surface is (X), and how fast that changes further away from the hit (Y)
            float2 Wave(float away)
            {
                float time = max(0, _Hit.w);
                float front = away - time * WaveSpeed;
                float ring = .050 * exp(-front * front * 9 - time * .5);
                float bowl = .10 * exp(-away * away * 6 - time * .9);
                return float2(ring - bowl, -18 * front * ring + 12 * away * bowl) * smoothstep(0, .2, time);
            }

            float AwayFromHit(float3 direction)
            {
                return acos(clamp(dot(direction, _Hit.xyz), -1, 1));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 direction = normalize(input.positionOS.xyz);
                float3 position = input.positionOS.xyz * (1 + Wave(AwayFromHit(direction)).x);
                output.positionCS = TransformObjectToHClip(position);
                output.place = direction;
                output.view = TransformWorldToObject(GetCameraPositionWS()) - position;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = PlaceInPainting(input.place);
                float2 stepX = ddx(place), stepY = ddy(place);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                half3 map = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place, stepX, stepY).rgb;
                float3 normal = normalize(input.place);
                half heat = 0;
                UNITY_BRANCH
                if (_Hit.w >= 0)
                {
                    float time = _Hit.w, away = AwayFromHit(normal);
                    float3 toHit = _Hit.xyz - normal * dot(normal, _Hit.xyz);
                    normal = normalize(normal + toHit / max(.05, length(toHit)) * Wave(away).y);

                    // The edge of the glow is as uneven as the clouds are, and cool clouds drift in front of it
                    half wide = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place * float2(2, 1.5) + .37, stepX * 2, stepY * 1.5).g - .55h;
                    half fine = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place * float2(7, 9) + float2(time * .012, .11), stepX * 7, stepY * 9).g - .55h;
                    float ragged = away + wide * 1.1 + fine * .35;
                    float reach = .34 + 1.05 * (1 - exp(-time * .8));
                    half inside = smoothstep(reach, reach - .7, ragged);
                    half cooled = exp(-time * (.20 + .38 * saturate(away / reach)));
                    float front = (ragged - time * WaveSpeed) / .10;
                    heat = inside * cooled * saturate(.95h - wide * 1.5h - fine * 2.6h) + exp(-front * front - time * .9) * .5;
                    heat = saturate(heat * smoothstep(0, .12, time));
                }

                half toSun = dot(normal, _Sun);
                half toEyes = saturate(dot(normal, normalize(input.view)));
                half light = pow(saturate(toSun), .85h) * _Light * lerp(1, .36h + .64h * pow(toEyes, .55h), _Air);
                half edge = 1 - toEyes;
                edge *= edge;
                half3 color = lerp(map * light, _AirColor * saturate(toSun + .1h), .4h * _Air * edge * edge);
                color = color * (1 - .85h * saturate(heat * 2.2h)) + Fire(heat);
                color += map * (_Glow * .8h);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
