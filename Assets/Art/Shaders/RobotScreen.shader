// The screen that rolls out of the robot's backpack: a thin sheet full of LEDs, with a strip of solar cells along the top
// and the bottom. The words come from UI Toolkit (see WordsPrinter). Every LED takes the ink that is under it, so the
// letters are made of the same dots as the eyes of the robot. The sheet of build_screen.py goes from the drum to the bar.
Shader "SolAR/Robot Screen"
{
    Properties
    {
        _Open("Rolled Out", Range(0, 1)) = 1
        [Toggle] _ToTheLeft("Rolls Out To The Left", Float) = 0
        _Leds("Leds (Columns Rows)", Vector) = (160, 64, 0, 0)
        _Size("Sheet, And Height Of The Words (Metres)", Vector) = (.42, .194, .168, 0)

        [Header(Words)]
        [NoScaleOffset] _Words("Words (white on black)", 2D) = "black" {}
        _WordsOnSheet("Place On The Sheet (X Y Width Height)", Vector) = (0, 0, 0, 0)
        _WordsBefore("Place Of The Words Before It", Vector) = (0, 0, 0, 0)
        _WordsBelow("On The Lower Half (Empty = One Print On All Of It)", Vector) = (0, 0, 0, 0)
        _WordsBelowBefore("On The Lower Half Before It", Vector) = (0, 0, 0, 0)
        _Wipe("From The Old To The New Words", Range(0, 1)) = 1

        [Header(Colors)]
        _LedColor("Led", Color) = (1, .80, .50, 1)
        _PanelColor("Panel", Color) = (.016, .026, .028, 1)
        _CellColor("Solar Cell", Color) = (.026, .046, .150, 1)
        _WireColor("Wire Between The Cells", Color) = (.50, .42, .30, 1)
        _BackColor("Back", Color) = (.40, .22, .08, 1)

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }
        Cull Off

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _WordsOnSheet;
            float4 _WordsBefore;
            float4 _WordsBelow;
            float4 _WordsBelowBefore;
            float4 _Leds;
            float4 _Words_TexelSize;
            float4 _Size;
            half4 _LedColor;
            half4 _PanelColor;
            half4 _CellColor;
            half4 _WireColor;
            half4 _BackColor;
            half4 _KeyColor;
            half4 _SkyColor;
            half4 _GroundColor;
            half4 _SunColor;
            float _Open;
            float _ToTheLeft;
            float _Wipe;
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
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include "PropLighting.hlsl"
            #include "MascotLed.hlsl"

            TEXTURE2D(_Words);
            SAMPLER(sampler_Words);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0; // from the drum to the bar, and from the lower to the upper boom
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0; // in metres from the lower left corner, as the player sees it
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                half fogFactor : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.fogFactor = ComputeFogFactor(output.positionCS.z);
                // What is still rolled up is the part next to the drum. To the left, the sheet hangs upside down.
                float2 place = float2(1 - (1 - input.uv.x) * _Open, input.uv.y);
                output.place = lerp(place, 1 - place, _ToTheLeft) * _Size.xy;
                return output;
            }

            /// How much of the LED at this place is under a letter, or of the pixel when that is bigger than half an LED.
            /// The place jumps from LED to LED, so the shader can't find out by itself which mipmap it needs.
            half Ink(float2 led, float pixel, float4 onSheet, float4 below)
            {
                float2 leds = _Leds.xy;
                if (below.z > 0)
                {
                    leds.y *= .5;
                    bool isBelow = led.y < leds.y;
                    onSheet = isBelow ? below : onSheet;
                    led.y -= isBelow ? 0 : leds.y;
                }

                float2 perLed = onSheet.zw / leds;
                float2 middle = onSheet.xy + led * perLed;
                float mip = log2(max(max(pixel, .5) * perLed.x * _Words_TexelSize.z, 1));
                half ink = 0;
                for (int i = 0; i < 4; i++)
                    ink += SAMPLE_TEXTURE2D_LOD(_Words, sampler_Words, middle + (float2(i & 1, i >> 1) - .5) * .5 * perLed, mip).r;
                return onSheet.z > 0 ? smoothstep(.22h, .72h, ink * .25h) : 0;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                PropSurface surface;
                surface.normal = normalize(input.normalWS);
                surface.occlusion = 1;
                surface.metal = 0;
                // The panel mirrors little, or a bright planet turns it grey and the words are hard to read
                half shine = .38h;
                half3 glow = 0;

                float edge = (_Size.y - _Size.z) * .5;
                float2 position = float2(input.place.x / _Size.x, (input.place.y - edge) / _Size.z) * _Leds.xy;
                Led led = LedAt(position);
                // The side that the player reads. The order of the corners changes when the sheet hangs upside down
                bool isFront = dot(surface.normal, GetWorldSpaceViewDir(input.positionWS)) > 0;

                if (!isFront)
                {
                    surface.normal = -surface.normal;
                    surface.albedo = _BackColor.rgb;
                    surface.roughness = .45h;
                    shine = 1;
                }
                else if (position.y < 0 || position.y > _Leds.y)
                {
                    float2 cell = float2(input.place.x / .0140, frac(min(input.place.y, _Size.y - input.place.y) / edge));
                    float2 size = max(fwidth(input.place.xy), 1e-6);
                    half wire = saturate(1 - (min(frac(cell.x), 1 - frac(cell.x)) * .0140 - .0004) / size.x);
                    wire = max(wire, saturate(1 - (min(cell.y, 1 - cell.y) * edge - .0005) / size.y));
                    surface.albedo = lerp(_CellColor.rgb * (.85h + .3h * PropHash(floor(cell.xx))), _WireColor.rgb, wire);
                    surface.roughness = .30h;
                    shine = .8h;
                }
                else
                {
                    float2 here = lerp(position, led.center, led.detail);
                    // A bright column runs over the screen and leaves the new words behind it
                    float front = _Wipe * (_Leds.x + 12);
                    half isNew = saturate(front - here.x);
                    half ink = lerp(
                        Ink(here, led.pixel, _WordsBefore, _WordsBelowBefore),
                        Ink(here, led.pixel, _WordsOnSheet, _WordsBelow),
                        isNew);
                    half column = saturate(1 - abs(front - 1.5 - here.x) / 2) * (_Wipe < 1 ? .55h : 0);
                    half on = max(ink, column);

                    surface.albedo = _PanelColor.rgb * (1 + led.light * .9h);
                    surface.roughness = .55h;
                    glow = lerp(_LedColor.rgb, half3(1, .97, .90), .25h) * on * (led.light * .92h + .10h);
                    glow += _LedColor.rgb * .008h * led.light;
                }

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                half3 color = PropShade(surface, input.positionWS, lamps) * shine + glow;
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
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            float4 Vertex(Attributes input) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(input);
                float3 position = TransformObjectToWorld(input.positionOS.xyz);
                float3 normal = TransformObjectToWorldNormal(input.normalOS);
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(position, normal, _LightDirection)));
            }

            half4 Fragment() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
