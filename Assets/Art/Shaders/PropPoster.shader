// A printed poster that rolls down from a rod. The sheet is a flat grid; this shader hangs it from the rod, bows it a
// little and lets it end in the wooden bar. The words come from UI Toolkit (see PrintedWords).
Shader "SolAR/Prop Poster"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _BaseMap("Print", 2D) = "white" {}
        [NoScaleOffset] _WearMap("Lost Ink (R) Shade (G) Stain (B)", 2D) = "black" {}
        [Normal][NoScaleOffset] _NormalMap("Folds", 2D) = "bump" {}
        _Open("Unrolled", Range(0, 1)) = 1
        _Height("Paper Height", Float) = .52
        [HideInInspector] _Ripple("Height, How Far It Is", Vector) = (0, 0, 0, 0) // Set by PosterPaper
        _PaperColor("Paper", Color) = (.933, .851, .690, 1)
        _BackColor("Back", Color) = (.851, .741, .541, 1)

        [Header(Two inks instead of a full print)]
        _Picture("Picture (Rock Gas Ring, 0 For A Full Print)", Vector) = (0, 0, 0, 0)
        _LightInk("Light Ink", Color) = (.95, .85, .66, 1)
        _DarkInk("Dark Ink", Color) = (.48, .25, .11, 1)

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)

        [Header(Words)]
        [NoScaleOffset] _Words("Words (white on black)", 2D) = "black" {}
        _WordsOnSheet("Place On The Sheet (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _WordsOnPoster("Place On The Poster (From Height)", Vector) = (.0154, .2154, 0, 0)
        _WordsColor("Ink", Color) = (.984, .914, .765, 1)
        _WordsWear("Wear", Range(0, .5)) = .13
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "PropLighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _WordsOnSheet;
                float4 _WordsOnPoster;
                half4 _Picture;
                half4 _PaperColor;
                half4 _BackColor;
                half4 _LightInk;
                half4 _DarkInk;
                half4 _KeyColor;
                half4 _SkyColor;
                half4 _GroundColor;
                half4 _SunColor;
                half4 _WordsColor;
                float4 _Ripple;
                float _Open;
                float _Height;
                half _WordsWear;
            CBUFFER_END

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            TEXTURE2D(_WearMap);
            SAMPLER(sampler_WearMap);
            TEXTURE2D(_NormalMap);
            SAMPLER(sampler_NormalMap);
            TEXTURE2D(_Words);
            SAMPLER(sampler_Words);

            struct Attributes
            {
                float4 positionOS : POSITION; // X in metres, Y from 0 at the rod to -1 at the bar
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float3 tangentWS : TEXCOORD3;
                half shade : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hanging() { return max(.012, _Height * _Open); }

            /// The paper leaves the roll at the back, bows a little and ends in the bar
            float3 Bend(float x, float along)
            {
                float bow = .013 * cos(x * 6.2) - .004 + .0035 * sin(x * 15 + along * 5);
                // The knock of the bar runs through the paper
                float ripple = _Ripple.x * sin(6.28319 * (1.3 * along - _Ripple.y)) * along * (1 - .4 * along);
                return float3(x, -Hanging() * along, ripple + lerp(.012 + .010 * (1 - _Open), 0, along) - _Open * sin(PI * along) * bow);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float x = input.positionOS.x, along = -input.positionOS.y;
                float3 position = Bend(x, along);
                float3 right = Bend(x + .004, along) - position;
                float3 down = Bend(x, along + .01) - position;
                output.positionWS = TransformObjectToWorld(position);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(cross(right, down));
                output.tangentWS = TransformObjectToWorldDir(right);
                output.uv = float2(.5 + x / .48, Hanging() * (1 - along) / _Height);
                output.shade = 1 - .45 * exp(-Hanging() * along / .018); // In the shadow of the rod
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half4 art = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                half3 inks = lerp(_LightInk.rgb, _DarkInk.rgb, dot(art.rgb, _Picture.rgb));
                half3 print = lerp(art.rgb, lerp(_PaperColor.rgb, inks, art.a), dot(_Picture.rgb, 1));

                float2 place = float2(input.uv.x, (input.uv.y - _WordsOnPoster.x) / _WordsOnPoster.y);
                half ink = SAMPLE_TEXTURE2D(_Words, sampler_Words, _WordsOnSheet.xy + saturate(place) * _WordsOnSheet.zw).r;
                ink *= abs(place.y - .5) < .5 ? 1 : 0;
                print = lerp(print, _WordsColor.rgb, ink * (ink > .01h ? PropInk(input.uv * float2(480, 520), _WordsWear) : 0));

                half3 wear = SAMPLE_TEXTURE2D(_WearMap, sampler_WearMap, input.uv).rgb;
                print = lerp(print, _PaperColor.rgb, wear.r * .82h * (1 - ink * .6h)) * wear.g * (1 - wear.b * half3(.05, .16, .34));

                float3 relief = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv));
                float3 normal = normalize(input.normalWS);
                float3 tangent = normalize(input.tangentWS);
                float3 bitangent = cross(normal, tangent);
                bitangent *= bitangent.y < 0 ? -1 : 1;

                // Whether this is the printed side, no matter in which order the corners of the mesh are drawn
                bool printed = dot(normal, GetWorldSpaceViewDir(input.positionWS)) > 0;
                PropSurface surface;
                surface.normal = normalize(relief.x * tangent + relief.y * bitangent + relief.z * normal) * (printed ? 1 : -1);
                surface.albedo = printed ? print : _BackColor.rgb * wear.g;
                surface.occlusion = input.shade;
                surface.roughness = .86h;
                surface.metal = 0;

                PropLamps lamps;
                lamps.key = _KeyColor.rgb * input.shade;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                half3 color = PropShade(surface, input.positionWS, lamps);

                // Paper in front of a lamp glows: the light of the model sun behind it comes through, a bit warmer
                float3 toSun = _ModelSun.xyz - input.positionWS;
                half behind = saturate(-dot(surface.normal, toSun) * rsqrt(max(dot(toSun, toSun), .0001)));
                color += surface.albedo * lamps.sun * half3(1, .86h, .66h) * (ModelSunlight(toSun) * behind * .26h * input.shade);
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
