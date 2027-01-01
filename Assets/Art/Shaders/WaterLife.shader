// An animal of light in dark water, that the player drew with one line. A light behind clear skin: brightest at its edges, with rows of
// sparks that run along it, like on a comb jelly. WaterAnimalView makes the mesh: the line, a round body and two eyes.
Shader "SolAR/Water Life"
{
    Properties
    {
        _Lost("How much red, green and blue is gone after a metre", Color) = (.085, .028, .019, 0)
        _LineWidth("Half as wide as the line, in metres", Float) = .017
        [HideInInspector] _Color("Its Color", Color) = (.3, 1, .8, 1)
        [HideInInspector] _Life("It has a body", Float) = 0
        [HideInInspector] _Shown("Shown", Float) = 1
        [HideInInspector] _Blink("Its eyes are open", Float) = 1
        [HideInInspector] _Length("As long as the drawing", Float) = 1
        [HideInInspector] _Number("Which animal", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-30" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" "DisableBatching" = "True" }

        Pass
        {
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Lost;
                float _LineWidth;
                half4 _Color;
                float _Life;
                half _Shown;
                half _Blink;
                float _Length;
                float _Number;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                /// For the line: which way it goes. For the body: the way out
                float3 directionOS : NORMAL;
                /// 0 = line, 1 = body, 2 = eye. Then for the line: its side and the metres along it. For the body: how far around. For an eye: its corner and size
                float4 shape : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 shape : TEXCOORD0;
                /// From its head (0) to its tail (1), the time for this animal, and how much the light on its edge counts
                float3 along : TEXCOORD1;
                half3 light : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float kind = input.shape.x;
                float3 place = input.positionOS.xyz;
                float along = saturate(.5 - place.z / max(_Length, .01));
                float time = _Time.y + _Number * 1.7;
                // It has no body yet: then the drawing is a flat line in its own plane
                float life = kind < .5 ? _Life : _Life * (1 + .22 * sin(min(_Life, 1) * 9) * (1 - _Life));
                if (kind > .5)
                    place.x *= life;
                // It breathes, and beats its tail
                place.xy *= 1 + .045 * _Life * sin(time * 2.1 + along * 3);
                place.x += _Life * _Length * .13 * along * along * sin(along * 4.6 - time * 3.4);

                float3 positionWS = TransformObjectToWorld(place);
                float3 toEyes = normalize(GetCameraPositionWS() - positionWS);
                float3 directionWS = TransformObjectToWorldDir(input.directionOS);
                float edge = 1;
                if (kind < .5)
                {
                    float3 aside = normalize(cross(directionWS, toEyes) + float3(1e-5, 0, 0));
                    // In the drawing it trembles a little, because it wants to live
                    float width = _LineWidth * (1 + .25 * sin(input.shape.z * 9 - time * 6) * (1 - _Life));
                    positionWS += aside * (input.shape.y * width * lerp(1, .55, _Life));
                }
                else if (kind < 1.5)
                {
                    edge = 1 - abs(dot(directionWS, toEyes));
                }
                else
                {
                    float3 aside = normalize(cross(float3(0, 1, 0), toEyes));
                    float size = input.shape.w * length(TransformObjectToWorldDir(float3(0, 1, 0), false)) * saturate(_Life * 2 - .6);
                    positionWS += (aside * -input.shape.y + cross(toEyes, aside) * input.shape.z) * size + toEyes * size * .5;
                }

                output.positionCS = TransformWorldToHClip(positionWS);
                output.shape = input.shape;
                output.along = float3(along, time, edge);
                output.light = exp(-_Lost.rgb * distance(positionWS, GetCameraPositionWS())) * _Shown;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float kind = input.shape.x;
                half3 color = _Color.rgb;
                half light;
                if (kind < .5)
                {
                    half side = input.shape.y;
                    // Beads of light that run along the line
                    half beads = .72h + .28h * sin(input.shape.z * 38 - input.along.y * 7);
                    light = exp(-side * side * 5) * saturate((1 - abs(side)) * 4) * beads * lerp(1.25h, .42h, _Life);
                    color = lerp(color, 1, exp(-side * side * 26) * .55h);
                }
                else if (kind < 1.5)
                {
                    half edge = saturate(input.along.z);
                    half skin = .035h + .62h * edge * edge * edge;
                    // Eight rows of sparks
                    half row = abs(sin(input.shape.y * 4 * PI));
                    row = row * row * row * row * row * row * row * row;
                    half sparks = saturate(sin(input.along.x * 30 - input.along.y * 4.2 + floor(input.shape.y * 4) * 1.9));
                    sparks *= sparks * sparks;
                    light = (skin + row * sparks * .55h) * _Life;
                    color = lerp(color, color.gbr, .30h * input.along.x);
                }
                else
                {
                    float2 at = input.shape.yz;
                    at.y /= max(_Blink, .05);
                    half away = length(at);
                    half ball = smoothstep(1, .86, away);
                    half pupil = smoothstep(.60, .50, length(at - float2(0, -.04)));
                    half shine = smoothstep(.24, .14, length(at - float2(-.20, .26)));
                    light = ball * (1 - .97h * pupil) + shine;
                    color = lerp(color, 1, .80h) * .95h;
                    light *= saturate(_Life * 3 - 1.2h);
                }

                return half4(color * light * input.light, 0);
            }
            ENDHLSL
        }
    }
}
