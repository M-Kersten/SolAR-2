// Real, used objects: wood, brass, enamel and paper, with baked pictures for colour, surface and relief. Words are drawn
// by UI Toolkit into a texture (see PrintedWords) and laid on the object, so they get the same light and wear.
Shader "SolAR/Prop"
{
    Properties
    {
        [MainTexture] _BaseMap("Color", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _SurfaceMap("Occlusion (R) Roughness (G) Metal (B)", 2D) = "white" {}
        [Normal][NoScaleOffset] _NormalMap("Normal", 2D) = "bump" {}
        _Metal("Metal", Range(0, 1)) = 1
        _Faded("Faded (not available)", Range(0, 1)) = 0
        _GlowColor("Lamp Behind It", Color) = (0, 0, 0, 1)
        _GlowFrom("Lamp Starts At X, In Metres", Float) = -100

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)

        [Header(Words)]
        [Toggle(_WORDS)] _HasWords("Has Words", Float) = 0
        [NoScaleOffset] _Words("Words (white on black)", 2D) = "black" {}
        _WordsOnProp("Place On The Prop (X Y Width Height)", Vector) = (0, 0, .1, .1)
        _WordsOnSheet("Place On The Sheet (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _WordsColor("Ink", Color) = (.114, .165, .161, 1)
        _WordsColorBelow("Second Ink", Color) = (.114, .165, .161, 1)
        _WordsSplit("Second Ink Below", Range(0, 1)) = 0
        _WordsWear("Wear", Range(0, .5)) = .22
        _WordsDepth("Cut In", Range(0, 1)) = 0
        _WordsFoil("Gold Foil", Range(0, 1)) = 0
        [Toggle] _WordsOnBack("On The Side Away From The Player", Float) = 0

        [Header(Lanterns of a lookout deck)]
        [KeywordEnum(None, Lit, Lantern)] _DeckLanterns("Gets their light, or is one of them", Float) = 0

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
            float4 _WordsOnProp;
            float4 _WordsOnSheet;
            half4 _BaseColor;
            half4 _GlowColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            half4 _SunColor;
            half4 _WordsColor;
            half4 _WordsColorBelow;
            float _GlowFrom;
            half _WordsSplit;
            half _WordsWear;
            half _WordsDepth;
            half _WordsFoil;
            half _WordsOnBack;
            half _Metal;
            half _Faded;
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
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_local _ _WORDS
            #pragma shader_feature_local _ _DECKLANTERNS_LIT _DECKLANTERNS_LANTERN
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "PropLighting.hlsl"
            #include "Air.hlsl"
            #if defined(_DECKLANTERNS_LIT) || defined(_DECKLANTERNS_LANTERN)
            #include "LanternLight.hlsl"
            #endif

            TEXTURE2D(_SurfaceMap);
            SAMPLER(sampler_SurfaceMap);
            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);
            TEXTURE2D(_Words);
            SAMPLER(sampler_Words);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                #if defined(_DECKLANTERNS_LANTERN)
                /// 0 = frame, 1 = glass, 2 = the ring to carry it, and which lantern
                float2 part : TEXCOORD1;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float4 tangentWS : TEXCOORD3;
                half fogFactor : TEXCOORD4;
                float3 words : TEXCOORD5; // place in the words, and whether this side faces the player
                half4 air : TEXCOORD6;
                float4 shadowPlace : TEXCOORD8;
                #if defined(_DECKLANTERNS_LANTERN)
                float2 part : TEXCOORD7;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            #if defined(_DECKLANTERNS_LANTERN)
            /// How far the ring of each lantern has turned, in radians
            float4 _LanternRings;

            /// Where the ring hangs in the lantern, and how high the flame is, in metres
            static const float RingHeight = 1;
            static const float2 Flame = float2(.869, .922);
            static const float FlameWidth = .0098;

            /// The ring to carry a lantern turns around the line between its two ends
            void TurnRing(inout float3 position, inout float3 normal, float2 part)
            {
                if (part.x < 1.5)
                    return;

                int lantern = (int)(part.y + .5);
                float2 turn;
                sincos(_LanternRings[lantern], turn.x, turn.y);
                float2 from = float2(position.y - RingHeight, position.z - LanternsZ[lantern]);
                position.yz = float2(RingHeight, LanternsZ[lantern]) + float2(from.x * turn.y - from.y * turn.x, from.x * turn.x + from.y * turn.y);
                normal.yz = float2(normal.y * turn.y - normal.z * turn.x, normal.y * turn.x + normal.z * turn.y);
            }

            /// A flame in the middle of the glass. The line from the eye passes it at some distance: that says how much of it the eye sees, so
            /// for two eyes the flame really is inside
            half3 FlameBehindGlass(float3 positionWS, float2 part)
            {
                int lantern = (int)(part.y + .5);
                float3 place = mul(_ToDeck, float4(positionWS, 1)).xyz;
                float3 along = mul((float3x3)_ToDeck, positionWS - GetCameraPositionWS());
                float2 from = place.xz - float2(LanternsX[lantern], LanternsZ[lantern]);
                float closest = -dot(from, along.xz) / max(dot(along.xz, along.xz), 1e-5);
                float height = (place.y + along.y * closest - Flame.x) / (Flame.y - Flame.x);
                float2 miss = from + along.xz * closest;
                // It is lit from below, so only its tip gives way to the wind and to its own restlessness
                float tip = saturate(height);
                float2 lean = _LanternWind.xz * .016 + .0022 * sin(_Time.y * float2(5.3, 7.9) + lantern * 2.1);
                miss -= lean * tip * tip;

                float width = FlameWidth * (.35 + 1.9 * sqrt(tip) * (1 - tip));
                half flame = exp(-dot(miss, miss) / (width * width)) * smoothstep(-.18, .12, height) * smoothstep(1.25, .8, height);
                // Old glass is a bit milky, so all of it glows, most of all close to the flame
                float2 away = float2(length(miss) / .027, (height - .45) / 1.3);
                half milk = exp(-dot(away, away));
                half strength = _Lanterns[lantern];
                return strength * (flame * half3(1.6, 1.15, .55) + milk * half3(.72, .25, .035) + half3(.10, .034, .006));
            }
            #endif

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                #if defined(_DECKLANTERNS_LANTERN)
                TurnRing(input.positionOS.xyz, input.normalOS, input.part);
                output.part = input.part;
                #endif
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.shadowPlace = ShadowPlaceOn(output.positionWS, output.normalWS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.fogFactor = ComputeFogFactor(output.positionCS.z);
                output.air = AirBetween(output.positionWS);
                // The player sees a prop from the side of -Z, like a panel
                float side = _WordsOnBack > .5 ? -1 : 1;
                float2 place = float2(input.positionOS.x * side, input.positionOS.y);
                output.words = float3((place - _WordsOnProp.xy) / _WordsOnProp.zw + .5, -input.normalOS.z * side);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                PropSurface surface;
                half3 baked = SAMPLE_TEXTURE2D(_SurfaceMap, sampler_SurfaceMap, input.uv).rgb;
                surface.albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * _BaseColor.rgb;
                surface.occlusion = baked.r;
                surface.roughness = max(baked.g, .05h);
                surface.metal = baked.b * _Metal;

                #if defined(_WORDS)
                float2 place = input.words.xy;
                float2 onSheet = _WordsOnSheet.xy + saturate(place) * _WordsOnSheet.zw;
                half inside = all(abs(place - .5) < .5) && input.words.z > .5 ? 1 : 0;
                half ink = SAMPLE_TEXTURE2D(_Words, sampler_Words, onSheet).r * inside;
                half worn = ink > .01h ? PropInk(place * _WordsOnProp.zw * 1000, _WordsWear) : 0;
                // Cut letters catch the light on their lower edge
                half above = SAMPLE_TEXTURE2D(_Words, sampler_Words, onSheet + float2(0, .0011 / _WordsOnProp.w * _WordsOnSheet.w)).r * inside;
                surface.albedo = lerp(surface.albedo, half3(1, .92, .78), saturate(above - ink) * _WordsDepth * .5h);
                half3 inkColor = place.y < _WordsSplit ? _WordsColorBelow.rgb : _WordsColor.rgb;
                surface.albedo = lerp(surface.albedo, inkColor, ink * worn);
                half foil = ink * worn * _WordsFoil;
                surface.metal = lerp(surface.metal, .55h, foil);
                surface.roughness = lerp(surface.roughness, .32h, foil);
                #endif

                half gray = dot(surface.albedo, half3(.3, .59, .11));
                surface.albedo = lerp(surface.albedo, gray * half3(.62, .60, .55) + .06h, _Faded);

                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                surface.normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                float x = (input.words.x - .5) * _WordsOnProp.z + _WordsOnProp.x;
                half3 glow = _GlowColor.rgb * smoothstep(_GlowFrom - .003, _GlowFrom + .004, x);
                half3 color = PropShade(surface, input.positionWS, lamps, SunOn(input.shadowPlace)) + surface.albedo * glow;
                #if defined(_DECKLANTERNS_LIT)
                color += surface.albedo * LanternLight(input.positionWS, surface.normal, .2h) * surface.occlusion;
                #elif defined(_DECKLANTERNS_LANTERN)
                UNITY_BRANCH
                if (input.part.x < .5 || input.part.x > 1.5)
                    color += surface.albedo * LanternLight(input.positionWS, surface.normal, .2h);
                else if (any(_Lanterns))
                    color += FlameBehindGlass(input.positionWS, input.part);
                #endif
                #if defined(_DECKLANTERNS_LANTERN)
                // Glass with nothing behind it is dark
                color *= 1 - .72h * _LanternsOut * (input.part.x > .5 && input.part.x < 1.5);
                #endif
                return half4(MixFog(color, input.fogFactor) * input.air.a + input.air.rgb, 1);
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
