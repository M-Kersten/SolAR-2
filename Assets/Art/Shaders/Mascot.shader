// The mascot brings its own light. The app has no light in space, in the galaxy and over passthrough, so a lit material
// turns black there. A small photo studio hangs around the robot, turned to the player, so it is lit alike in every scene.
// The ones that live on a planet get their light from the sun there, with its shadows, or they look like a cut-out.
// The face is a screen of LEDs. MascotFaceView moves the two eyes on it.
Shader "SolAR/Mascot"
{
    Properties
    {
        [MainTexture] _BaseMap("Color", 2D) = "white" {}
        [NoScaleOffset] _MaskMap("Occlusion (R) Smoothness (G) Glow (B) Metal (A)", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        _EmissionColor("Glow Color", Color) = (0.35, 0.85, 1, 1)
        _KeyColor("Light", Color) = (1, 0.97, 0.92, 1)
        _SkyColor("Fill From Above", Color) = (0.62, 0.68, 0.8, 1)
        _GroundColor("Fill From Below", Color) = (0.36, 0.33, 0.42, 1)
        [Toggle(_SUN)] _HasSun("Light From The Sun Of The Planet", Float) = 0
        _ShadowStrength("Darkness Of The Shadows On It", Range(0, 1)) = 1

        [Header(Eyes in LEDs)]
        _LeftEye("Left Eye (X Y Width Height)", Vector) = (10.4, 0, 5.8, 7.8)
        _LeftLids("Left Lids (Top Slope Bottom Arch)", Vector) = (20, 0, -20, 0)
        _RightEye("Right Eye (X Y Width Height)", Vector) = (-10.4, 0, 5.8, 7.8)
        _RightLids("Right Lids (Top Slope Bottom Arch)", Vector) = (20, 0, -20, 0)
        _Voice("Voice", Range(0, 1)) = 0
        _Snow("Snow On It", Range(0, 1)) = 0
        _SnowIsBlack("Dark Dust Instead Of Snow", Range(0, 1)) = 0
        [HideInInspector] _ScarfPull("Scarf: where its tips are pulled to (metres)", Vector) = (0, 0, 0, 0)
        [HideInInspector] _ScarfWave("Scarf: how far it waves (metres), and where in the wave (W)", Vector) = (0, 0, 0, 0)

        [HideInInspector] _BaseColor("Base Color", Color) = (1, 1, 1, 1)
        [HideInInspector] _Cutoff("Alpha Cutoff", Float) = 0.5
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/SurfaceInput.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _BaseColor;
            half4 _EmissionColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            float4 _LeftEye;
            float4 _LeftLids;
            float4 _RightEye;
            float4 _RightLids;
            float4 _ScarfPull;
            float4 _ScarfWave;
            half _Voice;
            half _Snow;
            half _SnowIsBlack;
            half _HasSun;
            half _ShadowStrength;
            half _Cutoff;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #pragma shader_feature_local _SUN
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Sunlight.hlsl"
            #include "MascotLed.hlsl"
            #include "MirrorLight.hlsl"
            #include "PhotoLight.hlsl"
            #include "PlaceLight.hlsl"
            #include "LanternLight.hlsl"
            #include "Air.hlsl"

            TEXTURE2D(_MaskMap);
            SAMPLER(sampler_MaskMap);
            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                float2 screen : TEXCOORD1; // the place on the face in LEDs, far below zero for the rest of the robot
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 uv : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float3 viewWS : TEXCOORD2;
                float3 playerWS : TEXCOORD3;
                half fogFactor : TEXCOORD4;
                float4 tangentWS : TEXCOORD5;
                half sunlight : TEXCOORD7;
                float3 positionWS : TEXCOORD6;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The light of the sun when it starts to shine and the planets are born, set by PlanetBirthView. W is how bright
            /// it is, 0 at any other moment
            float4 _YoungSun;

            half YoungSunlight(float3 position, float3 normal)
            {
                float3 toSun = _YoungSun.xyz - position;
                float distance = max(dot(toSun, toSun), .1);
                return _YoungSun.w * saturate(dot(normal, toSun * rsqrt(distance)) * .8h + .2h) / distance;
            }

            /// The flame under the robot, set by RobotFlame. W is how bright it is
            float4 _RobotFlame;

            /// Light that comes and goes, from all sides. The same as for all props
            half4 _PassingLight;

            /// The dark line of the horizon is what makes metal look like metal
            half Horizon(float up, half roughness)
            {
                return 1 - (1 - smoothstep(.0, .30, abs(up + .12))) * .6h * (1 - roughness);
            }

            // In a place the lamps of the robot are dimmed, and take a bit of the color that there is. The light of the place loses some of
            // its color, or a white shell would not be white any more
            static const half OwnTint = .4h;
            static const half RobotInPlace = .8h;
            static const half ColorOfPlace = .65h;
            /// Somebody who lives there gets nearly all of their light from the place
            static const half GuestInPlace = .85h;

            /// Light on the robot: on a white surface, and in a mirror
            struct Lit
            {
                half3 diffuse;
                half3 mirrored;
            };

            /// @param own The light that the robot brings itself
            /// @param ray What the surface mirrors
            Lit AddPlace(Lit own, float3 position, float3 normal, float3 ray, half roughness, half occlusion)
            {
                float3 toFlame = _RobotFlame.xyz - position;
                float flame = dot(toFlame, toFlame);
                half facing = saturate(dot(normal, toFlame * rsqrt(flame + 1e-6)) * .7h + .3h);
                half3 around = half3(.08h, .26h, .44h) * (_RobotFlame.w * facing / (1 + flame * 220));
                UNITY_BRANCH
                if (_PlaceShare > 0)
                {
                    half3 average = half3(_PlaceRed.w, _PlaceGreen.w, _PlaceBlue.w);
                    half3 left = _PlaceOwn * lerp(1, average / max(max(average.r, average.g), max(average.b, 1e-3h)), OwnTint);

                    // He is smaller than five squares of the shadow map, so not the shadow of himself. His folds are dark already
                    Light sun = GetMainLight();
                    half3 sunlight = sun.color * SunAt(position + sun.direction * .3);
                    around += PlaceLight(normal) + _PassingLight.rgb + LanternLight(position, normal, .2h);
                    half3 light = around * occlusion + sunlight * saturate(dot(normal, sun.direction) * .88h + .12h) * lerp(.6h, 1, occlusion) * .84h;
                    own.diffuse = own.diffuse * left + lerp(dot(light, half3(.2126h, .7152h, .0722h)), light, ColorOfPlace) * RobotInPlace;

                    half glint = exp((dot(ray, sun.direction) - 1) * 2 / max(roughness * roughness, .02h));
                    own.mirrored = own.mirrored * left + PlaceLight(ray) * 1.4h * Horizon(ray.y, roughness) + sunlight * glint * 1.2h;
                }
                else
                {
                    own.diffuse += around * occlusion;
                }

                return own;
            }

            // The point between the eyes. With the light turned to each eye apart, the two eyes would see different highlights
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            /// Snow lies on everything that is turned up. With more of it there are also patches on the sides. In metres
            static const float SnowDepth = .009;
            static const half3 DarkDust = half3(.062h, .048h, .043h);

            /// @param up How far the surface is turned up, from -1 to 1
            half SnowOn(float up, half patches)
            {
                return smoothstep(0, .2h, up + patches * .55h - lerp(1.35h, .24h, _Snow));
            }

            float SnowHash(float2 cell)
            {
                float3 p = frac(float3(cell.xyx) * .1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            /// It moves along with the robot, because it follows its picture
            half SnowPatches(float2 uv)
            {
                float2 place = uv * 34, cell = floor(place), f = frac(place);
                f = f * f * (3 - 2 * f);
                return lerp(lerp(SnowHash(cell), SnowHash(cell + float2(1, 0)), f.x), lerp(SnowHash(cell + float2(0, 1)), SnowHash(cell + 1), f.x), f.y);
            }

            // The two tails of the scarf in the picture. The first one starts at X, the other one at Y, and both go up from Z. W is how long they are
            static const float4 ScarfTails = float4(36, 51, 12, 10) / 64;

            /// The tails stay behind when the robot flies, and wave. Everything else stays where it is
            float3 MoveScarf(float2 uv)
            {
                float along = (uv.y - ScarfTails.z) / ScarfTails.w;
                along = uv.x > ScarfTails.x && along > 0 && along < 1.02 ? along : 0;
                float phase = uv.x > ScarfTails.y ? 1.9 : 0;
                return _ScarfPull.xyz * (along * along) + _ScarfWave.xyz * (along * sin(along * 7.5 + phase - _ScarfWave.w));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz) + MoveScarf(input.uv);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                // The glass of the face goes along, or the snow on the shell behind it would come through
                UNITY_BRANCH
                if (_Snow > 0)
                    positionWS += output.normalWS * (SnowDepth * SnowOn(output.normalWS.y, 0));
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = float4(input.uv, input.screen);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.viewWS = GetWorldSpaceNormalizeViewDir(positionWS);
                output.fogFactor = ComputeFogFactor(output.positionCS.z);
                output.sunlight = YoungSunlight(positionWS, output.normalWS);
                output.positionWS = positionWS;

                // From the robot to the player, and not the way the player looks, or the light would sway with the head
                float3 toPlayer = PlayerPosition() - float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
                output.playerWS = normalize(float3(toPlayer.x, 0, toPlayer.z) + float3(0, 0, 1e-4));
                return output;
            }

            half Lamp(float2 position, float2 size, float2 blur)
            {
                float2 edge = 1 - smoothstep(size - blur, size + blur, abs(position));
                return edge.x * edge.y;
            }

            /// The walls and the floor of the studio, in a mirror
            half3 StudioWalls(float up, half roughness)
            {
                half blur = roughness * .9h + .05h;
                return lerp(_GroundColor.rgb, _SkyColor.rgb, smoothstep(-.3h - blur, .3h + blur, up)) * .7h;
            }

            /// Its lamps in a mirror: a large one overhead, and a tall one on each side. x = side, y = up, z = player
            half3 StudioLamps(float3 ray, half roughness)
            {
                half blur = roughness * .9h + .05h;
                float2 overhead = ray.xz / max(ray.y, .08);
                // Brightest at the back, so that it fades out towards the eyes
                half top = Lamp(overhead - float2(-.12, .50), float2(.75, .42), float2(.55, blur)) * smoothstep(.05, .3, ray.y) * (1 - smoothstep(.0, .95, overhead.y) * .88h);
                half left = Lamp(ray.yz / max(-ray.x, .08) - float2(.15, -.10), float2(.75, .14), float2(.45, blur + .05)) * smoothstep(.05, .3, -ray.x);
                half right = Lamp(ray.yz / max(ray.x, .08) - float2(.10, -.50), float2(.7, .20), float2(.6, blur + .08)) * smoothstep(.05, .3, ray.x);
                return _KeyColor.rgb * (top * 5.0h + left * 1.6h + right * 1.0h) * (1 - roughness * .7h);
            }

            /// Distances in LEDs, below zero is inside. x = to the edge of the eye, with the top and the bottom cut away by
            /// the lids. y = to the edge of the whole eye.
            float2 EyeEdge(float2 position, float4 eye, float4 lids)
            {
                position -= eye.xy;
                // An ellipse. This is not the exact distance, but it is right near the edge, where it counts
                float2 scaled = position / eye.zw;
                float size = length(scaled);
                float whole = size * (size - 1) / max(length(scaled / eye.zw), 1e-3);
                float top = position.y - lids.x - lids.y * position.x;
                float bottom = lids.z + lids.w * (1 - scaled.x * scaled.x) - position.y;
                return float2(max(whole, max(top, bottom)), whole);
            }

            float2 EyesEdge(float2 position)
            {
                return min(EyeEdge(position, _LeftEye, _LeftLids), EyeEdge(position, _RightEye, _RightLids));
            }

            half3 Face(float2 position, half3 glow)
            {
                Led led = LedAt(position);
                float2 here = EyesEdge(position);
                float edge = lerp(here.x, EyesEdge(led.center).x, led.detail);
                half on = saturate(.5 - edge / max(led.pixel, 1));
                half core = saturate(-edge * .16h);

                half3 lit = lerp(glow, 1, .10h + core * .38h) * on * (led.light * .85h + .22h);
                half3 halo = glow * exp(-max(here.y, 0) * .42 - max(here.x, 0) * .16) * .08h;
                return lit + halo + half3(.003h, .0045h, .008h) * led.light;
            }

            /// The warm lights keep the glass clean around the eyes. In LEDs
            half SnowOnFace(float up, float2 position)
            {
                return SnowOn(up - 2 * saturate(2 - EyesEdge(position).y * .3), SnowPatches(position * .0087));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv.xy).rgb;
                half4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, input.uv.xy);
                half roughness = 1 - mask.g;
                half metal = mask.a;

                // Full precision: half precision shows steps in the sharp reflections on the glass
                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv.xy));
                bool isFace = input.uv.z > -500;
                half snow = 0;
                UNITY_BRANCH
                if (_Snow > 0)
                {
                    half patches = SnowPatches(input.uv.xy);
                    snow = isFace ? SnowOnFace(input.normalWS.y, input.uv.zw) : SnowOn(input.normalWS.y, patches);
                    albedo = lerp(albedo, lerp(lerp(half3(.60h, .69h, .84h), half3(.88h, .91h, .95h), saturate(input.normalWS.y * .55h + .35h + patches * .4h)), DarkDust, _SnowIsBlack), snow);
                    mask = lerp(mask, half4(1, .12h, 0, 0), snow);
                    relief = lerp(relief, float3(0, 0, 1), snow * .6);
                    roughness = 1 - mask.g;
                    metal = mask.a;
                }
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                float3 normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);
                float3 view = normalize(input.viewWS);
                float3 front = normalize(input.playerWS);
                float3 side = float3(front.z, 0, -front.x);

                // Wrapped light has no hard edge between light and dark, which keeps the shell soft and clean
                float3 light = normalize(float3(0, .95, 0) + front * .8 - side * .55);
                half3 key = _KeyColor.rgb;
                half wrap = .3h;
                #if defined(_SUN)
                Light sun = SunOn(input.positionWS, input.normalWS);
                light = sun.direction;
                key *= sun.color * lerp(1, sun.shadowAttenuation, _ShadowStrength);
                wrap = .1h;
                #endif
                half wrapped = saturate(dot(normal, light) * (1 - wrap) + wrap);
                half3 fill = lerp(_GroundColor.rgb, _SkyColor.rgb, normal.y * .5h + .5h) * mask.r * .42h;

                // Lights that somebody points at it
                half3 beams = half3(1, .74h, .42h) * input.sunlight;
                #if defined(_SUN)
                UNITY_BRANCH
                if (_MirrorPlace.w > 0)
                    beams += sun.color * MirrorLight(input.positionWS) * saturate(dot(normal, -_MirrorBeam) * .8h + .2h) * 2.6h;
                #endif
                UNITY_BRANCH
                if (_PhotoLight.w > 0)
                    beams += half3(1, .95h, .86h) * PhotoLight(input.positionWS, normal) * 1.5h;

                // What it mirrors: the walls of the studio, or everything around it in this place
                float3 ray = reflect(-view, normal);
                half3 walls = StudioWalls(ray.y, roughness);
                half lamps = 1;
                #if defined(_SUN)
                half inPlace = GuestInPlace * _PlaceShare;
                fill = lerp(fill, (PlaceLight(normal) + _PassingLight.rgb) * mask.r, inPlace);
                fill += LanternLight(input.positionWS, normal, .2h) * mask.r;
                walls = lerp(walls, PlaceLight(ray) * 1.4h + _PassingLight.rgb, inPlace);
                lamps = 1 - .5h * _PlaceShare;
                #endif

                Lit lit;
                lit.diffuse = key * wrapped * lerp(.6h, 1, mask.r) * .84h + fill;
                lit.mirrored = walls * Horizon(ray.y, roughness) + StudioLamps(float3(dot(ray, side), ray.y, dot(ray, front)), roughness) * lamps;
                #if !defined(_SUN)
                lit = AddPlace(lit, input.positionWS, normal, ray, roughness, mask.r);
                #endif
                half3 color = albedo * (lit.diffuse + beams * .42h) * (1 - metal);

                half grazing = 1 - saturate(dot(normal, view));
                half fresnel = grazing * grazing;
                fresnel *= fresnel * grazing;
                half3 mirror = lerp(.04h, albedo, metal);
                mirror += (max(mask.g, mirror) - mirror) * fresnel * .8h;
                color += lit.mirrored * mirror * lerp(.35h, 1, mask.r) * saturate(mask.g * 1.6h);
                #if !defined(_SUN)
                // The edge catches what is behind it, so it stands loose from the painting
                color += PlaceLight(-view) * (grazing * grazing * grazing * .4h * _PlaceShare * mask.r);
                #endif

                half3 glow = _EmissionColor.rgb * (1 + _Voice * .35h);
                color = lerp(color, glow * (1 - grazing * .25h) + .12h, mask.b);
                half3 face = Face(input.uv.zw, glow);
                color += isFace ? face * (1 - snow) : 0;
                #if defined(_SUN)
                // Somebody who lives there also stands far away
                half4 air = AirBetween(input.positionWS);
                color = color * air.a + air.rgb;
                #endif
                return half4(MixFog(color, input.fogFactor), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex ShadowPassVertex
            #pragma fragment ShadowPassFragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/Shaders/ShadowCasterPass.hlsl"
            ENDHLSL
        }
    }
}
