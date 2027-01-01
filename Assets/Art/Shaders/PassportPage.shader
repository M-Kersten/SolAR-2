// A page of the passport. The print comes from UI Toolkit (see PassportPrints), the shape from PaperSheet. The guide's stamp
// is drawn here: wet ink is dark and shiny, and while it dries the page changes into the one with what the player learned.
// A new answer in the story is written on it from left to right. A stamp above the page throws a shadow: the lower, the sharper.
// A circle drawn by hand means that the player can press what is in it, like the ones of DrawnRing.shader. A page of two halves
// has a fold in the middle.
Shader "SolAR/Passport Page"
{
    Properties
    {
        [NoScaleOffset] _Pages("All Pages", 2D) = "white" {}
        _PageOnSheet("Page (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _NextPageOnSheet("Next Page (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _Change("Change To The Next Page", Range(0, 1)) = 0
        [HideInInspector] _NewStop("New Answer (X Y Of Its Picture From The Upper Left In Millimetres, How Much Is Written, Wet)", Vector) = (0, 0, 0, 0)
        _PaperColor("Paper", Color) = (.937, .851, .671, 1)
        _Size("Size In Millimetres", Vector) = (116, 154, 0, 0)

        [Header(Stamp)]
        [NoScaleOffset] _Stamp("Stamp (Alpha)", 2D) = "black" {}
        _StampPlace("Place From The Lower Left, Size (Millimetres)", Vector) = (58, 89, 54, 0)
        _StampColor("Ink", Color) = (.612, .141, .094, 1)
        _StampAngle("Angle", Float) = 0
        _StampInk("Ink On The Page", Range(0, 1)) = 0
        _StampWear("Wear", Range(0, .5)) = .24
        _Wet("Wet", Range(0, 1)) = 0
        [HideInInspector] _StampShade("Shadow (X Y Height In Metres, Strength)", Vector) = (0, 0, 0, 0)

        [Header(Circle around something to press)]
        _CirclePlace("Place From The Lower Left, Radius To The Side And Up (Millimetres)", Vector) = (64, 91, 33, 28)
        _CircleWidth("Width (Millimetres)", Float) = 1.25
        _CircleColor("Ink", Color) = (.09, .388, .416, 1)
        _CircleDrawn("How Much Is Drawn", Range(0, 1)) = 0

        [Header(Light)]
        _KeyColor("Lamp", Color) = (1, .94, .87, 1)
        _SkyColor("From Above", Color) = (.30, .33, .40, 1)
        _GroundColor("From Below", Color) = (.13, .11, .10, 1)
        _SunColor("Model Sun", Color) = (0, 0, 0, 1)
        _LowestLight("Lowest", Range(0, 1)) = .5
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
                float4 _PageOnSheet;
                float4 _NextPageOnSheet;
                float4 _Size;
                float4 _StampPlace;
                float4 _StampShade;
                float4 _NewStop;
                float4 _CirclePlace;
                half4 _CircleColor;
                half4 _PaperColor;
                half4 _StampColor;
                half4 _KeyColor;
                half4 _SkyColor;
                half4 _GroundColor;
                half4 _SunColor;
                float _StampAngle;
                half _Change;
                half _StampInk;
                half _StampWear;
                half _Wet;
                half _LowestLight;
                half _CircleWidth;
                half _CircleDrawn;
            CBUFFER_END

            TEXTURE2D(_Pages);
            SAMPLER(sampler_Pages);
            TEXTURE2D(_Stamp);
            SAMPLER(sampler_Stamp);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float2 stamp : TEXCOORD3;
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
                output.uv = input.uv;

                float2 away = (input.uv * _Size.xy - _StampPlace.xy) / _StampPlace.z;
                float s, c;
                sincos(radians(_StampAngle), s, c);
                output.stamp = float2(away.x * c + away.y * s, away.y * c - away.x * s) + .5;
                return output;
            }

            half3 PageColor(float4 place, float2 uv)
            {
                return SAMPLE_TEXTURE2D(_Pages, sampler_Pages, place.xy + saturate(uv) * place.zw).rgb;
            }

            /// How much ink of the circle is here. The line goes round a bit more than once, and moves outwards meanwhile.
            /// Nobody draws a perfect circle, and that is how the player sees that it is not printed
            half CircleInk(float2 away)
            {
                const float turn = 6.28319, length = 1.09;
                float2 part = away / _CirclePlace.zw;
                float distance = max(1e-3, sqrt(dot(part, part)));
                // From parts of the radius to millimetres, or the line would be thin where a long circle is narrow
                float millimetres = distance / max(1e-3, sqrt(dot(part / _CirclePlace.zw, part / _CirclePlace.zw)));
                float start = frac(atan2(part.x, part.y) / turn + .27);
                float pixel = max(fwidth(away.x) + fwidth(away.y), 1e-3) * .7;
                half ink = 0;
                for (int lap = 0; lap < 2; lap++)
                {
                    float along = start + lap;
                    float path = 1 + .075 * (along - .5) + .012 * sin(turn * 2 * along + 1) + .008 * sin(turn * 3 * along + 4);
                    half press = .82 + .18 * sin(turn * along + 2);
                    half here = saturate(.5 - (abs(distance - path) * millimetres - _CircleWidth * press / 2) / pixel);
                    ink = max(ink, here * step(along, _CircleDrawn * length));
                }

                return ink;
            }

            bool IsIn(float2 place, float4 area) { return all(place > area.xy) && all(place < area.zw); }

            /// The page that changes, while somebody writes an answer on it: the picture, the name, the two lines of the answer, and last
            /// the planet beside the picture. The places are the ones of StoryPage.cs
            half3 WriteStop(half3 print, half3 next, float2 millimetres, out half wet)
            {
                const float pictureEnd = 22, nameEnd = 70, firstLineEnd = 115, answerEnd = 160, end = 170, side = 29.5;
                float2 place = float2(millimetres.x, _Size.y - millimetres.y) - _NewStop.xy;
                float across = (place.x + side) / (2 * side);
                float along = -1;
                if (IsIn(place, float4(-20.5, 1, -11.5, 11)))
                    along = lerp(answerEnd, end, (place.x + 20.5) / 9);
                else if (IsIn(place, float4(-13, -15, 13, 11.6)))
                    along = lerp(0, pictureEnd, (place.x + 13) / 26);
                else if (IsIn(place, float4(-side, 11.6, side, 22.6)))
                    along = lerp(pictureEnd, nameEnd, across);
                else if (IsIn(place, float4(-side, 22.6, side, 32)))
                    along = lerp(nameEnd, firstLineEnd, across);
                else if (IsIn(place, float4(-side, 32, side, 42)))
                    along = lerp(firstLineEnd, answerEnd, across);

                wet = 0;
                if (along < 0)
                    return lerp(print, next, _Change);

                // The same paper without anything on it
                half3 blank = PageColor(_NextPageOnSheet, float2(1.5 / _Size.x, millimetres.y / _Size.y));
                float ahead = _NewStop.z * (end + 4) - along;
                half written = smoothstep(-1, 1.5, ahead);
                half ink = saturate(dot(abs(next - blank), 1) * 2.5h);
                wet = ink * written * _NewStop.w * lerp(1, exp(-max(0, ahead) / 45), .45h);
                return lerp(lerp(print, blank, _Change), next, written) * (1 - .3h * wet);
            }

            /// A stamp hangs above the page, and the lamp is above the left shoulder of the player. Place and stamp in metres
            half StampShadow(float2 place)
            {
                float height = _StampShade.z;
                float radius = .027 + .3 * height;
                float soft = .002 + .55 * height;
                float2 away = place - _StampShade.xy - height * float2(.32, -.5);
                return .6h * _StampShade.w * smoothstep(radius + soft, radius - soft, length(away)) / (1 + 14 * height);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float2 millimetres = input.uv * _Size.xy;
                half3 print = PageColor(_PageOnSheet, input.uv);
                half3 next = PageColor(_NextPageOnSheet, input.uv);
                half wetWords = 0;
                UNITY_BRANCH
                if (_NewStop.x > 0)
                    print = WriteStop(print, next, millimetres, wetWords);
                else
                    print = lerp(print, next, _Change);

                half inside = all(abs(input.stamp - .5) < .5) ? 1 : 0;
                half ink = SAMPLE_TEXTURE2D(_Stamp, sampler_Stamp, input.stamp).a * inside * _StampInk;
                ink *= ink > .01h ? PropInk(millimetres, _StampWear * (1 - _Wet * .7h)) : 0;
                print = lerp(print, _StampColor.rgb * (1 - .45h * _Wet), ink);

                UNITY_BRANCH
                if (_CircleDrawn > 0)
                    print = lerp(print, _CircleColor.rgb, CircleInk(millimetres - _CirclePlace.xy));

                float3 normal = normalize(input.normalWS);
                // Whether this is the printed side, no matter in which order the corners of the mesh are drawn
                bool printed = dot(normal, GetWorldSpaceViewDir(input.positionWS)) > 0;
                half3 paper = printed ? print : _PaperColor.rgb;

                // Handled often: stains, and edges that turned brown
                float2 edge = min(millimetres, _Size.xy - millimetres);
                half old = .55h * exp(-min(edge.x, edge.y) / 3.5);
                old += .5h * smoothstep(.5h, .95h, .6h * PropNoise(millimetres * .055 + 3) + .4h * PropNoise(millimetres * .21));
                paper *= lerp(1, half3(.80, .66, .48), saturate(old));
                paper *= .965h + .05h * PropNoise(millimetres * 2.6);
                UNITY_BRANCH
                if (_Size.x > 150)
                {
                    // Worn at the right of the fold, and dark in it
                    float fold = millimetres.x - _Size.x * .5;
                    paper *= 1 - .30h * exp(-abs(fold) * 1.6) - .07h * exp(-max(0, -fold) * .35) * step(fold, 0);
                    paper += .05h * exp(-abs(fold - 1.1) * 1.8);
                }

                UNITY_BRANCH
                if (_StampShade.w > 0)
                    paper *= 1 - (printed ? StampShadow(millimetres * .001) : 0);

                PropSurface surface;
                surface.normal = printed ? normal : -normal;
                surface.albedo = paper;
                surface.occlusion = 1;
                surface.roughness = lerp(.92h, .25h, max(ink * _Wet, wetWords) * (printed ? 1 : 0));
                surface.metal = 0;

                PropLamps lamps;
                lamps.key = _KeyColor.rgb;
                lamps.sky = _SkyColor.rgb;
                lamps.ground = _GroundColor.rgb;
                lamps.sun = _SunColor.rgb;
                half3 color = PropShade(surface, input.positionWS, lamps);
                // The player has to be able to read it on the night side of a planet too
                return half4(max(color, paper * _LowestLight * (1 - _LampsOff)), 1);
            }
            ENDHLSL
        }
    }
}
