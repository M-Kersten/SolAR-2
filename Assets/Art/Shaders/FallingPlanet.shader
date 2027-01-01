// A planet that comes so close that it fills half of the sky. It is a real ball, and it always stays behind the ground and in front of the stars: near the
// horizon the hills are further away than its nearest side. The object has the radius of the planet, and its poles above and below.
Shader "SolAR/Falling Planet"
{
    Properties
    {
        [NoScaleOffset] _Painting("Map (360 x 180 degrees)", 2D) = "grey" {}
        _Light("How bright it is", Range(0, 4)) = 1.12
        _Spin("Rounds in a minute", Float) = 0
        _AirColor("Color of the air at the edge", Color) = (.35, .62, 1, 1)
        _Glow("Pointed At", Range(0, 1)) = 0
        [Header(Seen from this object)]
        _Sun("Way To The Sun", Vector) = (0, 1, 0, 0)
        _Pole("Pole Of The Ring", Vector) = (0, 1, 0, 0)
        _Shadow("Shadow of the ring on it", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+20" "RenderPipeline" = "UniversalPipeline" }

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

            CBUFFER_START(UnityPerMaterial)
                float4 _Sun;
                float4 _Pole;
                half4 _AirColor;
                float _Spin;
                half _Light;
                half _Glow;
                half _Shadow;
            CBUFFER_END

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

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                // Just in front of the furthest that there is
                #if UNITY_REVERSED_Z
                output.positionCS.z = output.positionCS.w * 2e-6;
                #else
                output.positionCS.z = output.positionCS.w * (1 - 2e-6);
                #endif
                output.place = input.positionOS.xyz;
                output.view = TransformWorldToObject(GetCameraPositionWS()) - input.positionOS.xyz;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float2 place = PlaceInPainting(input.place);
                // Where the two ends of the map meet, the place jumps a whole round
                float2 stepX = ddx(place), stepY = ddy(place);
                stepX.x -= round(stepX.x);
                stepY.x -= round(stepY.x);
                place.x -= frac(_Time.y * _Spin / 60);
                half3 map = SAMPLE_TEXTURE2D_GRAD(_Painting, sampler_Painting, place, stepX, stepY).rgb;
                float3 normal = normalize(input.place);
                half toSun = dot(normal, _Sun.xyz), toEyes = saturate(dot(normal, normalize(input.view)));
                half light = pow(saturate(toSun), .85h) * _Light * (.36h + .64h * pow(toEyes, .55h));

                // The ring stands between this place and the sun: from here, how far from the middle does the light go through its plane
                UNITY_BRANCH
                if (_Shadow > 0)
                {
                    float high = dot(normal, _Pole.xyz), slope = dot(_Sun.xyz, _Pole.xyz);
                    float along = -high / (abs(slope) < .02 ? .02 : slope);
                    float away = length(normal + _Sun.xyz * along);
                    half shaded = along > 0 ? smoothstep(1.35, 1.6, away) * smoothstep(2.75, 2.4, away) : 0;
                    light *= 1 - _Shadow * shaded * (.55h + .35h * sin(away * 41) * sin(away * 17));
                }

                half edge = 1 - toEyes;
                edge *= edge;
                half3 color = lerp(map * light, _AirColor.rgb * saturate(toSun + .15h), .45h * edge * edge);
                color += map * (_Glow * .8h);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
