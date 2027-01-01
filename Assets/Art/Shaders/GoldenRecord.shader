// The golden record of Voyager 2, with a baked picture on its front. The back is empty. There the line around a hand is drawn
// with chalk, and then cut into the gold. That line goes around all bones of the hand together, so every hand fits.
Shader "SolAR/Golden Record"
{
    Properties
    {
        [MainTexture] _BaseMap("Color", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _SurfaceMap("Occlusion (R) Roughness (G) Metal (B)", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}

        [Header(Hands On The Back)]
        _ChalkColor("Chalk", Color) = (1, .97, .90, 1)
        [HDR] _HotColor("Metal That Has Just Been Cut", Color) = (5, 1.7, .35, 1)

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)

        [HideInInspector] _Cutoff("Alpha Cutoff", Float) = .5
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
            half4 _ChalkColor;
            half4 _HotColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            half4 _SunColor;
            half _Cutoff;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "PropLighting.hlsl"

            #define HANDS 2
            // The same number as in HandOutline.cs
            #define BONES 23

            // Set by GoldenRecordView, in metres on the back of the record
            float4 _HandEnds[HANDS * BONES];   // one end of a bone, and the other one
            float4 _HandWidths[HANDS * BONES]; // how thick it is at both ends, which finger it is (0 is the palm), and the width of the line
            float4 _HandWrists[HANDS];         // the wrist, and the direction to the knuckles. That is so long that they are at 1
            float4 _HandLooks[HANDS];          // how clear the chalk is, how warm it is, how far the hand has been cut, and its number of bones

            TEXTURE2D(_SurfaceMap);
            SAMPLER(sampler_SurfaceMap);
            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float4 tangentWS : TEXCOORD3;
                float4 onBack : TEXCOORD4; // the place on the back, whether this is the back, and the fog
                UNITY_VERTEX_OUTPUT_STEREO
            };

            struct HandLine
            {
                half chalk;
                half warmth;   // of the chalk
                half groove;
                float2 slope;  // of the groove, down to its middle
                half heat;
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                // For who looks at the back, X goes to the left
                output.onBack = float4(-input.positionOS.x, input.positionOS.y, input.normalOS.z, ComputeFogFactor(output.positionCS.z));
                return output;
            }

            /// Adds the line around one hand
            /// place: on the back of the record, in metres. pixel: how large a pixel is there
            void DrawAround(int hand, float2 place, float pixel, inout HandLine result)
            {
                float4 look = _HandLooks[hand];
                UNITY_BRANCH
                if (look.w < 1)
                    return;

                int start = hand * BONES;
                int end = start + (int)look.w;
                float nearest = 1, palm = 1, finger = 1, otherFinger = 1, owner = 0;
                float2 outward = 0;
                for (int i = start; i < end; i++)
                {
                    float2 toPlace = place - _HandEnds[i].xy;
                    float2 bone = _HandEnds[i].zw - _HandEnds[i].xy;
                    float part = saturate(dot(toPlace, bone) / max(dot(bone, bone), 1e-9));
                    float2 away = toPlace - bone * part;
                    float size = length(away);
                    float gap = size - lerp(_HandWidths[i].x, _HandWidths[i].y, part);
                    if (gap < nearest)
                    {
                        nearest = gap;
                        outward = away / max(size, 1e-6);
                    }

                    // The two nearest fingers, because where they touch each other there is a line between them
                    float number = _HandWidths[i].z;
                    bool isOther = abs(number - owner) > .5;
                    if (number < .5)
                    {
                        palm = min(palm, gap);
                    }
                    else if (gap < finger)
                    {
                        otherFinger = isOther ? finger : otherFinger;
                        finger = gap;
                        owner = number;
                    }
                    else if (isOther)
                    {
                        otherFinger = min(otherFinger, gap);
                    }
                }

                float width = _HandWidths[start].w;
                float soft = max(width * .55, pixel);
                // A pencil goes around the outside of a hand
                float beside = nearest - width * 1.5;
                half around = saturate((width + soft - abs(beside)) / soft);
                float middle = (otherFinger - finger) * .5;
                half between = finger < 0 ? saturate((width * .8 + soft - middle) / soft) * saturate((palm - width * .6) / (width * 3.75)) : 0;
                half drawn = max(around, between);

                // The arm goes on, but the line doesn't
                float along = dot(place - _HandWrists[hand].xy, _HandWrists[hand].zw);
                drawn *= saturate((along + .16) / .22);

                half cut = saturate((look.z - along) * 40);
                half cooled = exp(-max(look.z - along, 0) * 2.4);
                half dust = PropInk(place * 1000, .30h);
                half chalk = drawn * (1 - cut) * look.x * dust;
                result.warmth = chalk > result.chalk ? look.y : result.warmth;
                result.chalk = max(result.chalk, chalk);
                result.groove = max(result.groove, drawn * cut);
                float down = around >= between ? -clamp(beside / width, -1, 1) : saturate(middle / width);
                result.slope += outward * (down * drawn * cut);
                float halo = exp(-beside * beside / (width * width * 22));
                result.heat += (drawn + halo * .22h * saturate((along + .1) * 8)) * cut * cooled * (look.z > 0);
            }

            /// The gold was turned on a lathe. Its fine rings spread the light of the lamp over two opposite wedges, and those turn
            /// along when the player moves their head
            /// place: from the middle of the record
            half Gleam(float2 place, float3 position, float3 normal)
            {
                // The same lamp as in PropSurroundings
                float3 toPlayer = PropPlayerPosition() - position;
                float3 front = normalize(float3(toPlayer.x, 0, toPlayer.z) + float3(0, 0, 1e-4));
                float3 lamp = normalize(front * .62 + float3(-front.z, 0, front.x) * -.55 + float3(0, .62, 0));
                float3 halfway = normalize(lamp + normalize(toPlayer));
                float far = length(place);
                float across = dot(halfway, TransformObjectToWorldDir(float3(-place.y, place.x, 0) / max(far, 1e-4), false));
                return exp(-across * across * 46) * smoothstep(.004, .05, far) * saturate(dot(normal, halfway) * 4 - 2.6);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                PropSurface surface;
                half3 baked = SAMPLE_TEXTURE2D(_SurfaceMap, sampler_SurfaceMap, input.uv).rgb;
                surface.albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * _BaseColor.rgb;
                surface.occlusion = baked.r;
                surface.roughness = max(baked.g, .05h);
                surface.metal = baked.b;

                HandLine hands = (HandLine)0;
                float2 place = input.onBack.xy;
                float pixel = max(length(ddx(place)), length(ddy(place)));
                UNITY_BRANCH
                if (input.onBack.z > .5)
                {
                    UNITY_LOOP
                    for (int hand = 0; hand < HANDS; hand++)
                        DrawAround(hand, place, pixel, hands);
                }

                // Turned to the player, so X goes to the left here too
                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                float3 normal = relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS;
                normal += TransformObjectToWorldDir(float3(-hands.slope.x, hands.slope.y, 0), false) * 1.1;
                surface.normal = normalize(normal);

                surface.albedo *= 1 - .45h * hands.groove;
                surface.occlusion *= 1 - .30h * hands.groove;
                half3 chalkColor = lerp(_ChalkColor.rgb, half3(1, .72h, .36h), hands.warmth);
                surface.albedo = lerp(surface.albedo, chalkColor, hands.chalk);
                surface.metal *= 1 - hands.chalk;
                surface.roughness = lerp(surface.roughness, .9h, hands.chalk);

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                half3 color = PropShade(surface, input.positionWS, lamps);
                half gleam = Gleam(float2(-place.x, place.y), input.positionWS, surface.normal) * surface.occlusion * (1 - _LampsOff);
                color += surface.albedo * lamps.key * (surface.metal * (1 - hands.groove) * gleam * .62h);
                color += chalkColor * (hands.chalk * (.25h + 1.1h * hands.warmth));
                color += _HotColor.rgb * (hands.heat * hands.heat);
                return half4(MixFog(color, input.onBack.w), 1);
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
            #include "Packages/com.unity.render-pipelines.universal/Shaders/ShadowCasterPass.hlsl"
            ENDHLSL
        }
    }
}
