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
            half _Voice;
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
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "MascotLed.hlsl"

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
                #if defined(_SUN)
                float3 positionWS : TEXCOORD6;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            // The point between the eyes. With the light turned to each eye apart, the two eyes would see different highlights
            float3 PlayerPosition()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = float4(input.uv, input.screen);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.viewWS = GetWorldSpaceNormalizeViewDir(positionWS);
                output.fogFactor = ComputeFogFactor(output.positionCS.z);
                #if defined(_SUN)
                output.positionWS = positionWS;
                #endif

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

            /// What a surface mirrors: a large lamp overhead, a tall one on each side, and a floor. x = side, y = up, z = player
            half3 Studio(float3 ray, half roughness)
            {
                half blur = roughness * .9h + .05h;
                half3 light = lerp(_GroundColor.rgb, _SkyColor.rgb, smoothstep(-.3h - blur, .3h + blur, ray.y)) * .7h;
                // The dark line of the horizon is what makes metal look like metal
                light *= 1 - (1 - smoothstep(.0, .30, abs(ray.y + .12))) * .6h * (1 - roughness);
                float2 overhead = ray.xz / max(ray.y, .08);
                // Brightest at the back, so that it fades out towards the eyes
                half top = Lamp(overhead - float2(-.12, .50), float2(.75, .42), float2(.55, blur)) * smoothstep(.05, .3, ray.y) * (1 - smoothstep(.0, .95, overhead.y) * .88h);
                half left = Lamp(ray.yz / max(-ray.x, .08) - float2(.15, -.10), float2(.75, .14), float2(.45, blur + .05)) * smoothstep(.05, .3, -ray.x);
                half right = Lamp(ray.yz / max(ray.x, .08) - float2(.10, -.50), float2(.7, .20), float2(.6, blur + .08)) * smoothstep(.05, .3, ray.x);
                return light + _KeyColor.rgb * (top * 5.0h + left * 1.6h + right * 1.0h) * (1 - roughness * .7h);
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

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv.xy).rgb;
                half4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, input.uv.xy);
                half roughness = 1 - mask.g;
                half metal = mask.a;

                // Full precision: half precision shows steps in the sharp reflections on the glass
                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv.xy));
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
                Light sun = GetMainLight(TransformWorldToShadowCoord(input.positionWS));
                light = sun.direction;
                key *= sun.color * lerp(1, sun.shadowAttenuation, _ShadowStrength);
                wrap = .1h;
                #endif
                half wrapped = saturate(dot(normal, light) * (1 - wrap) + wrap);
                half3 fill = lerp(_GroundColor.rgb, _SkyColor.rgb, normal.y * .5h + .5h) * mask.r;
                half3 color = albedo * (key * wrapped * lerp(.6h, 1, mask.r) * .84h + fill * .42h) * (1 - metal);

                half grazing = 1 - saturate(dot(normal, view));
                half fresnel = grazing * grazing;
                fresnel *= fresnel * grazing;
                half3 mirror = lerp(.04h, albedo, metal);
                mirror += (max(mask.g, mirror) - mirror) * fresnel * .8h;
                float3 ray = reflect(-view, normal);
                color += Studio(float3(dot(ray, side), ray.y, dot(ray, front)), roughness) * mirror * lerp(.35h, 1, mask.r) * saturate(mask.g * 1.6h);

                half3 glow = _EmissionColor.rgb * (1 + _Voice * .35h);
                color = lerp(color, glow * (1 - grazing * .25h) + .12h, mask.b);
                half3 face = Face(input.uv.zw, glow);
                color += input.uv.z > -500 ? face : 0;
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
