// A planet in the room of the player, in the light of the model sun: with a soft edge of the night, air around it, clouds that
// go around faster than the ground, cities, and the shadows of rings and moons. Everything is in one opaque pass. Clouds in a
// shell of their own would be 1.6 mm above the ground, and two eyes can't see that. The ball has a radius of 1 and its pole is
// along Y. It only turns in the picture, so nothing moves that the player points at.
Shader "SolAR/Planet Ball"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _BaseMap("Color", 2D) = "white" {}
        [Header(Light)]
        _Light("Brightness", Range(0, 3)) = 1.2
        _Soft("Edge Of The Night: How Soft", Range(0, .3)) = .08
        _LimbDark("Edge Of The Ball: How Light", Range(0, 1)) = .7
        _LimbPower("Edge Of The Ball: How Wide", Range(.2, 1)) = .6
        _NightLight("Night Side", Color) = (.24, .26, .32, 1)
        _RimColor("Air", Color) = (.58, .77, 1, 1)
        _Rim("How Much Air", Range(0, 2)) = .95
        [Header(Movement)]
        _Spin("Turns, In Degrees Per Second", Float) = 3
        _CloudSpin("Clouds, In Degrees Per Second", Float) = 3.6
        [Header(Relief)]
        [Toggle(_RELIEF)] _HasRelief("Has Relief", Float) = 0
        [Normal][NoScaleOffset] _ReliefMap("Relief (to the east and to the north)", 2D) = "bump" {}
        _ReliefStrength("How Deep", Range(0, 3)) = 1
        [Header(Earth)]
        [Toggle(_CLOUDS)] _HasClouds("Has Clouds, Cities And Sea", Float) = 0
        [NoScaleOffset] _SkyMap("Clouds (R) Cities (G) Sea (B)", 2D) = "black" {}
        [Header(Saturn)]
        [Toggle(_RINGS)] _HasRings("Has Rings", Float) = 0
        [NoScaleOffset] _RingMap("Rings (A: how much light they stop)", 2D) = "black" {}
        [Header(Jupiter)]
        _MoonShadow("Shadow Of A Moon: Size, Seconds To Cross, Pause, Height", Vector) = (0, 40, 35, -.12)
        [HideInInspector] _Shown("Light That Has Arrived", Range(0, 3)) = 1
        [HideInInspector] _Heat("Still Hot From Its Birth", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _CLOUDS
            #pragma shader_feature_local_fragment _RINGS
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _MoonShadow;
                half4 _RimColor;
                half4 _NightLight;
                float _Spin;
                float _CloudSpin;
                half _Light;
                half _Soft;
                half _LimbDark;
                half _LimbPower;
                half _Rim;
                half _ReliefStrength;
                half _Shown;
                half _Heat;
            CBUFFER_END

            TEXTURE2D(_BaseMap);   SAMPLER(sampler_BaseMap);
            TEXTURE2D(_ReliefMap); SAMPLER(sampler_ReliefMap);
            TEXTURE2D(_SkyMap);    SAMPLER(sampler_SkyMap);
            TEXTURE2D(_RingMap);   SAMPLER(sampler_RingMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float3 positionOS : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                // On a ball the place is the normal. A flat planet such as Saturn has a scale, and this takes care of that too
                output.normalWS = TransformObjectToWorldNormal(input.positionOS.xyz);
                output.positionOS = input.positionOS.xyz;
                return output;
            }

            half Bell(half x) { return exp(-x * x); }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // One direction for the whole ball: the model sun is so near that it would light much less than half of it
                float3 toSun = DirectionToSun(TransformObjectToWorld(float3(0, 0, 0)));
                float3 view = GetWorldSpaceNormalizeViewDir(input.positionWS);
                float3 normal = normalize(input.normalWS);
                float3 pole = TransformObjectToWorldDir(float3(0, 1, 0));
                float3 east = normalize(cross(normal, pole) + float3(1e-5, 0, 0));
                float3 north = cross(east, normal);

                // The place in the picture is calculated here, so there is no seam and nothing is bent at the poles
                float3 place = normalize(input.positionOS);
                float2 still = float2(.5 + atan2(place.x, -place.z) * INV_TWO_PI, .5 + asin(clamp(place.y, -1, 1)) * INV_PI);
                float2 across = ddx(still), down = ddy(still);
                across.x -= round(across.x);
                down.x -= round(down.x);

                // The ground goes to the east, so the picture has to slide to the west
                float2 uv = float2(still.x - frac(_Time.y * _Spin / 360), still.y);
                half3 map = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uv, across, down).rgb;
                half3 albedo = map;

                half day = dot(normal, toSun);
                half facing = day;
                half daylight = 1;
                #if defined(_RELIEF)
                half3 bump = UnpackNormal(SAMPLE_TEXTURE2D_GRAD(_ReliefMap, sampler_ReliefMap, uv, across, down));
                facing = dot(normalize((bump.x * east + bump.y * north) * _ReliefStrength + bump.z * normal), toSun);
                // No light on a slope that is already in the night
                daylight = smoothstep(-.03h, .08h, day);
                #endif

                #if defined(_CLOUDS)
                half3 ground = SAMPLE_TEXTURE2D_GRAD(_SkyMap, sampler_SkyMap, uv, across, down).rgb;
                half cities = ground.g * ground.g; // stored as a root, so that the dim ones survive
                half sea = ground.b;
                float2 cloudUv = float2(still.x - frac(_Time.y * _CloudSpin / 360), still.y);
                half cloud = SAMPLE_TEXTURE2D_GRAD(_SkyMap, sampler_SkyMap, cloudUv, across, down).r;
                // The shadow on this place comes from a cloud that is a bit closer to the sun
                float2 before = float2(dot(east, toSun) * .006, dot(north, toSun) * .012);
                half shadow = SAMPLE_TEXTURE2D_GRAD(_SkyMap, sampler_SkyMap, cloudUv + before, across, down).r;
                albedo = lerp(albedo * (1 - .55h * shadow * (1 - cloud)), .86h, cloud);
                #endif

                half towards = saturate(dot(normal, view));
                half lit = pow(saturate((facing + _Soft) / (1 + _Soft)), 1 + 3 * _Soft) * daylight;
                half limb = lerp(_LimbDark, 1, pow(max(towards, .001h), _LimbPower));
                half3 color = albedo * (lit * limb * _Light);

                #if defined(_CLOUDS)
                float3 halfway = normalize(toSun + normalize(BetweenTheEyes() - input.positionWS));
                half shine = saturate(dot(normal, halfway));
                half glint = pow(shine, 220) * .9h + pow(shine, 28) * .16h;
                color += half3(1, .90h, .74h) * (glint * sea * (1 - cloud) * saturate(day * 3) * _Light);
                // At the edge of the night the light has come a long way through the air
                color *= 1 + Bell((day - .05h) / .10h) * half3(.45h, -.02h, -.30h);
                color += half3(1, .66h, .28h) * (smoothstep(.04h, -.12h, day) * 2.8h * cities * (1 - .7h * cloud));
                #endif

                #if defined(_RINGS)
                // The rings lie flat in the plane of the equator. They stop light on its way to this place
                float squash = length(mul((float3x3)UNITY_MATRIX_M, float3(0, 1, 0))) / length(mul((float3x3)UNITY_MATRIX_M, float3(1, 0, 0)));
                float3 from = input.positionOS * float3(1, squash, 1);
                float3 way = mul((float3x3)UNITY_MATRIX_I_M, toSun) * float3(1, squash, 1);
                float steps = -from.y / (abs(way.y) < 1e-4 ? 1e-4 : way.y);
                float ring = length(from.xz + way.xz * steps);
                half dense = SAMPLE_TEXTURE2D_LOD(_RingMap, sampler_RingMap, float2((ring - 1) / 1.3, .5), 2).a;
                color *= 1 - .72h * dense * (steps > 0 && ring < 2.3);
                #endif

                // The shadow of a moon goes over the side of the day, and then it is gone for a while
                float passed = fmod(_Time.y, _MoonShadow.y + _MoonShadow.z) / _MoonShadow.y;
                float3 path = normalize(cross(pole, toSun));
                float3 spot = normalize(toSun - path * (passed * 3.2 - 1.6) + pole * _MoonShadow.w);
                color *= 1 - .93h * smoothstep(_MoonShadow.x, _MoonShadow.x * .6, length(normal - spot)) * (_MoonShadow.x > 0 && passed < 1);

                half thin = 1 - towards;
                color += _RimColor.rgb * (_Rim * thin * thin * thin * saturate(day * .8h + .30h));
                // Somebody who looks at the night with the sun behind it sees the light that comes around through the air
                half against = saturate(-dot(view, toSun));
                against *= against;
                color += _RimColor.rgb * (_Rim * 1.6h * against * against * thin * thin * thin * thin);
                // The light of the room itself, so that a night is never a hole in the room
                color = color * _Shown + albedo * _NightLight.rgb * (.55h + .45h * normal.y);
                color = lerp(color, half3(1.3h, .42h, .08h) * (.45h + dot(map, .55h)), _Heat * .85h);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
