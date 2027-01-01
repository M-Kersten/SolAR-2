// The mountains that the player drew (see DrawnMountainsView.cs), in the same light as the painting around them. At their foot they get the color of
// that painting, so nobody sees where they begin. Lines that are not the ridge itself are cracks in the ice.
Shader "SolAR/Drawn Ice"
{
    Properties
    {
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [NoScaleOffset] _Ice("How the ice leans (RG), and where there is frost on it (B)", 2D) = "grey" {}
        [NoScaleOffset] _Drawing("How dark each place is", 2D) = "black" {}
        _Sun("To the Sun", Vector) = (0, 1, 0, 0)
        _Planet("To Uranus", Vector) = (0, 1, 0, 0)
        _Tile("Size of the picture of the ice (metres)", Float) = 9.5
        _Rough("How rough it is", Range(0, 2)) = .85
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+5" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"

            TEXTURE2D(_Ice);
            SAMPLER(sampler_Ice);
            TEXTURE2D(_Drawing);
            SAMPLER(sampler_Drawing);
            float4 _Sun;
            float4 _Planet;
            float _Tile;
            half _Rough;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// Where the line from the eyes through this place comes to the map
                float2 drawn : TEXCOORD0;
                /// Red: how much of the Sun. Green: how much of the sky. Blue: above the plain. Alpha: below the ridge
                half4 light : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                half3 normal : TEXCOORD1;
                float2 drawn : TEXCOORD2;
                half4 light : TEXCOORD3;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.place = input.positionOS.xyz;
                output.normal = input.normalOS;
                output.drawn = input.drawn;
                output.light = input.light;
                return output;
            }

            /// The same as in the painter, so that both have the same white
            half3 Film(half3 color)
            {
                return color < .6h ? color : .6h + .4h * (1 - exp((.6h - color) / .4h));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 normal = normalize(input.normal);
                float3 place = input.place / _Tile;
                // From above on what lies flat, and from the front on what stands up
                float around = atan2(input.place.x, input.place.z) * 42 / _Tile;
                half flat = smoothstep(.55h, .85h, normal.y);
                half3 close = lerp(SAMPLE_TEXTURE2D(_Ice, sampler_Ice, float2(around, place.y)).rgb, SAMPLE_TEXTURE2D(_Ice, sampler_Ice, place.xz).rgb, flat);
                half3 wide = SAMPLE_TEXTURE2D(_Ice, sampler_Ice, float2(around, place.y + length(place.xz) * .4) * .23 + .31).rgb;
                half2 lean = ((close.xy - .5h) * 1.5h + (wide.xy - .5h) * 1.1h) * _Rough;
                half3 aside = normalize(half3(-normal.z, 0, normal.x) + half3(1e-3, 0, 0)), up = cross(aside, normal);
                half3 rough = normalize(normal + aside * lean.x + up * lean.y);

                half sun = saturate(dot(rough, _Sun.xyz)) * input.light.r * smoothstep(-.05h, .15h, dot(normal, _Sun.xyz));
                half sky = input.light.g * (.72h + .56h * close.b);
                // Frost stays on what lies flat. A steep side shows the ice
                half frost = smoothstep(-.10h, .95h, close.b * .55h + wide.b * .45h + (normal.y - .55h) * .9h);
                half3 ice = lerp(half3(.39h, .50h, .56h), half3(.74h, .74h, .725h), frost) * (.86h + .28h * wide.b);
                half3 light = half3(.98h, .936h, .867h) * sun + half3(.027h, .080h, .093h) * (saturate(dot(rough, _Planet.xyz)) * sky);
                light += half3(.050h, .064h, .080h) * sky + half3(.086h, .081h, .075h) * (sky * sky);
                half3 color = ice * light + half3(.016h, .070h, .092h) * ((.18h + .9h * (1 - frost)) * sky * (.30h + .70h * sun));

                half crack = smoothstep(.12h, .75h, SAMPLE_TEXTURE2D(_Drawing, sampler_Drawing, input.drawn).r) * saturate(input.light.a);
                color = lerp(color, half3(.012h, .055h, .078h) * (.4h + sun), crack * .88h);
                color = Film(color);

                UNITY_BRANCH
                if (input.light.b < 1)
                    // Loose ice lies against the foot, so that is not a straight line
                    color = lerp(SamplePainting(input.place), color, smoothstep(.45h * (1 - wide.b), .45h * (1 - wide.b) + .5h, input.light.b));
                return half4(color, 1);
            }
            ENDHLSL
        }
    }
}
