// A page of the passport. The print comes from UI Toolkit (see PassportPrints), the shape from PaperSheet. The guide's stamp
// is drawn here: wet ink is dark and shiny, and while it dries the page changes into the one with what the player learned.
Shader "SolAR/Passport Page"
{
    Properties
    {
        [NoScaleOffset] _Pages("All Pages", 2D) = "white" {}
        _PageOnSheet("Page (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _NextPageOnSheet("Next Page (X Y Width Height)", Vector) = (0, 0, 1, 1)
        _Change("Change To The Next Page", Range(0, 1)) = 0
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

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float2 millimetres = input.uv * _Size.xy;
                half3 print = PageColor(_PageOnSheet, input.uv);
                print = lerp(print, PageColor(_NextPageOnSheet, input.uv), _Change);

                half inside = all(abs(input.stamp - .5) < .5) ? 1 : 0;
                half ink = SAMPLE_TEXTURE2D(_Stamp, sampler_Stamp, input.stamp).a * inside * _StampInk;
                ink *= ink > .01h ? PropInk(millimetres, _StampWear * (1 - _Wet * .7h)) : 0;
                print = lerp(print, _StampColor.rgb * (1 - .45h * _Wet), ink);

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

                PropSurface surface;
                surface.normal = printed ? normal : -normal;
                surface.albedo = paper;
                surface.occlusion = 1;
                surface.roughness = lerp(.92h, .25h, ink * _Wet * (printed ? 1 : 0));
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
