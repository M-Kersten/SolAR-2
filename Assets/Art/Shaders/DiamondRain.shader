// Small diamonds that sink through the thick air, all around the deck. All of them are one mesh. They turn slowly, and every flat side flashes
// when it is just right.
Shader "SolAR/Diamond Rain"
{
    Properties
    {
        [NoScaleOffset] _Painting("What is around them (360 x 180 degrees)", 2D) = "black" {}
        _Box("The room that they fall in: half its width, its top and its bottom, from the eyes", Vector) = (22, 13, -5.2, 0)
        _Deck("No diamond falls closer to the middle than this", Float) = 2.1
        _Speed("Metres in a second", Float) = 1.15
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry+20" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Diamond.hlsl"

            float3 _Box;
            float _Deck;
            float _Speed;

            struct Attributes
            {
                /// On a diamond of 1 radius around its own middle
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// Its place in the box (0 to 1), and its size in metres
                float4 start : TEXCOORD0;
                /// Around which line it turns (from -1 to 1), and how fast it falls
                float4 spin : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 color : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Turn(float3 arm, float3 axis, float angle)
            {
                float sine, cosine;
                sincos(angle, sine, cosine);
                return arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));
            }

            /// A side of such a small diamond has one color, so it is enough to know it in its corners
            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float height = _Box.y - _Box.z;
                float fallen = frac(input.start.y + _Time.y * _Speed * input.spin.w / height);
                float3 place = float3((input.start.x * 2 - 1) * _Box.x, _Box.y - fallen * height, (input.start.z * 2 - 1) * _Box.x);
                place.xz += sin(_Time.y * .3 * input.spin.w + input.start.xz * 50) * .35;
                float away = max(.01, length(place.xz));
                place.xz *= max(1, (_Deck + input.start.x * .8) / away);

                float3 axis = normalize(input.spin.xyz + 1e-3);
                float angle = _Time.y * (.5 + 1.4 * input.start.z) + input.start.x * 40;
                // Far away it would be smaller than a pixel
                float size = max(input.start.w, away * .0021) * smoothstep(0, .06, fallen) * smoothstep(1, .985, fallen);
                float3 normal = Turn(input.normalOS, axis, angle);
                float3 position = place + Turn(input.positionOS.xyz, axis, angle) * size;
                output.positionCS = TransformObjectToHClip(position);

                float3 view = normalize(place - TransformWorldToObject(PlayerEyes()));
                half straight = saturate(-dot(normal, view));
                half mirror = DiamondMirror(straight);
                float3 back = reflect(view, normal);
                // What comes out of it was bent so often that it can come from anywhere
                float3 bent = normalize(reflect(refract(view, normal, 1 / DiamondIndex), normalize(axis.zxy + normal * .3)));
                half3 color = PaintingAt(back, 4) * mirror + PaintingAt(bent, 4) * (1.1h - mirror) + half3(.035h, .085h, .09h);
                color += half3(1, 1, .96h) * (Sparks(back, 50) * 2.2h) + half3(Sparks(bent, 40), Sparks(normalize(bent + axis * .10), 40), Sparks(normalize(bent + axis * .20), 40)) * 2.4h;
                for (int i = 0; i < 4; i++)
                {
                    float3 lantern = normalize(LanternPlaces[i] - place);
                    color += LanternColor * (pow(saturate(dot(back, lantern)), 90) * 5);
                    // Red leaves it a bit earlier than blue
                    half3 fire = half3(pow(saturate(dot(bent, lantern)), 60), pow(saturate(dot(bent, normalize(lantern + axis * .10))), 60), pow(saturate(dot(bent, normalize(lantern + axis * .20))), 60));
                    color += fire * 4;
                }
                output.color = color;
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
