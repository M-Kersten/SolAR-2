// Bubbles of oxygen on the leaves of the seagrass. In sunlight they grow like pearls, let go and rise. All of them are one mesh of small squares
// and move here, so they cost next to nothing. SeaGrassView only counts how long the sun shines on the grass.
Shader "SolAR/Leaf Bubbles"
{
    Properties
    {
        _Color("Color", Color) = (.80, 1, .98, 1)
        _Size("Smallest And Largest (metres)", Vector) = (.007, .021, 0, 0)
        _Growing("On The Leaf: Shortest And Longest (seconds)", Vector) = (2.2, 5, 0, 0)
        _Rising("How Fast They Rise: Slowest And Fastest (metres per second)", Vector) = (.34, .62, 0, 0)
        _Height("How High They Get (metres)", Float) = 3.4
        _Pearls("How Many Stay On Their Leaf", Range(0, 1)) = .3
        _Sway("The same as of the grass", Vector) = (.095, 0, .055, .17)
        _SwayWave("The same as of the grass", Float) = 3.2
        _Glow("Pointed At", Range(0, 1)) = 0
        [HideInInspector] _Shining("How long the sun shines on the grass (seconds)", Float) = 0
        [HideInInspector] _Share("How many there are", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Painting.hlsl"
            #include "SeaLight.hlsl"

            half4 _Color;
            float4 _Size;
            float4 _Growing;
            float4 _Rising;
            float _Height;
            float _Pearls;
            float _Shining;
            half _Share;
            half _Glow;

            struct Attributes
            {
                /// Where it sits on a leaf, and in the alpha of the corner how far that leaf sways
                float4 positionOS : POSITION;
                half4 color : COLOR;
                /// The corner of the square, and two chances
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 fromMiddle : TEXCOORD0;
                half4 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// The point between the eyes, so both eyes see the same bubble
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

                float2 chance = input.corner.zw;
                float other = frac(chance.x * 13.7 + chance.y * 5.3);
                float growing = lerp(_Growing.x, _Growing.y, chance.y);
                float speed = lerp(_Rising.x, _Rising.y, other);
                bool isPearl = other < _Pearls;
                float round = growing + _Height / speed;
                // They don't start together, and after that one follows the other from the same leaf
                float time = _Shining - chance.x * 3;
                float passed = isPearl ? clamp(time, 0, growing) : time - round * floor(max(time, 0) / round);
                float grown = saturate(passed / growing);
                float risen = max(passed - growing, 0);

                float3 place = input.positionOS.xyz + SwayAt(input.positionOS.xyz, input.color.a);
                // It lets go slowly, and then wobbles on its way up
                float height = speed * (risen - .35 * (1 - exp(-risen / .35)));
                float free = saturate(risen * 1.6);
                place += float3(sin(risen * 5.1 + chance.x * 40) * .035 * free, height, cos(risen * 4.3 + chance.y * 40) * .035 * free);

                float3 position = TransformObjectToWorld(place);
                float3 toPlayer = PlayerPosition() - position;
                float away = max(length(toPlayer), .01);
                float3 view = toPlayer / away;
                float3 right = normalize(cross(float3(0, 1, 0), view) + float3(1e-4, 0, 0));
                float3 up = cross(view, right);

                float wanted = lerp(_Size.x, _Size.y, chance.y * chance.y) * sqrt(grown) * (time > 0);
                // Smaller than a pixel they would flicker
                float size = max(wanted, .0011 * away) * (wanted > 0);
                float there = saturate((_Share * 1.15 - frac(chance.x * 7.31 + chance.y)) * 8);
                output.positionCS = TransformWorldToHClip(position + (right * input.corner.x + up * input.corner.y) * (size * there));
                output.fromMiddle = input.corner.xy;

                half seen = smoothstep(.35, .8, away) * smoothstep(_Height, _Height * .8, height) * (wanted * wanted) / max(size * size, 1e-9);
                half3 light = _Color.rgb * (1 + _Glow) + LampInSea(position) * .5h;
                output.light = half4(light, .22) * seen;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half fromMiddle = dot(input.fromMiddle, input.fromMiddle);
                // Silver at its edge, and with the light of the surface at the top
                half edge = saturate(1 - abs(fromMiddle - .66h) * 3.4) * .8h;
                float2 toShine = input.fromMiddle - float2(-.28, .36);
                half shine = saturate(1 - dot(toShine, toShine) * 11);
                half inside = saturate(1 - fromMiddle) * .22h;
                return input.light * (edge + shine * 1.2h + inside);
            }
            ENDHLSL
        }
    }
}
