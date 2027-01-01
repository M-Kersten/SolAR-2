// Real plants and things close to the player, in a place that is painted. The light on every corner was calculated from the
// painted sky (Docs/Planets/source/light_close.py), so they belong to it, and there is nothing left to calculate for a pixel.
Shader "SolAR/Close By"
{
    Properties
    {
        _LanternShare("Light of the lanterns on the deck", Range(0, 2)) = 1
        _FireShare("Light of a rocket or of northern lights that it catches", Range(0, 3)) = 0
        [Header(Wind)]
        _Sway("How far a tip goes (XYZ, metres), and how often in a second (W)", Vector) = (.03, 0, .015, .25)
        _SwayWave("From one gust to the next (metres)", Float) = 6
        _Flutter("How far a leaf shivers on its twig (metres)", Float) = .006
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            // A blade of grass and a leaf have no thickness, and light falls through them, so both sides look the same
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            #include "LanternLight.hlsl"

            half _LanternShare;
            half _FireShare;
            float _Flutter;
            /// Light that passes by. Set by RocketFireView
            half3 _PassingLight;
            /// While the deck sails through a cloud: its colour, and in alpha how much it covers. Set by CloudBankView
            half4 _CloudAir;

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// The light of the sky as sRGB, and how much it sways
                half4 color : COLOR;
                /// The light of the lanterns as sRGB, and a number that is the same for a whole leaf
                half4 lantern : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                half leaf = input.lantern.a;
                place += SwayAt(place, input.color.a);
                // Wood has the number 0, and does not shiver
                float shiver = _Time.y * (5 + 4 * leaf) + leaf * 60;
                place += float3(sin(shiver), .6 * sin(shiver * 1.31), cos(shiver * .83)) * (_Flutter * input.color.a * step(.001h, leaf));
                output.positionCS = TransformObjectToHClip(place);

                half3 sky = SRGBToLinear(input.color.rgb);
                half3 lantern = SRGBToLinear(input.lantern.rgb);
                // Every corner is lit by the lantern that is closest, and flickers along with that one
                half flame = any(_Lanterns) ? _Lanterns[(place.x > 0 ? 1 : 0) + (place.z > 0 ? 2 : 0)] : 1;
                // At night the lanterns still burn, but nothing may be brighter than what is up in the sky
                output.color = AtNight(sky) + lantern * (_LanternShare * flame * (1 - .55h * _Nightfall));
                // Its own color is not known here, but it looks the most like what it is in the light of the sky
                half3 own = sky / max(.02h, max(sky.r, max(sky.g, sky.b)));
                output.color += own * _PassingLight * _FireShare;
                output.color = lerp(output.color, _CloudAir.rgb, _CloudAir.a);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                return half4(input.color, 1);
            }
            ENDHLSL
        }
    }
}
