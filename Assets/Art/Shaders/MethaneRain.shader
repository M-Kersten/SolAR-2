// Rain on Titan. Every drop is a square that turns to the player, and all of them are one mesh. They fall here in the shader, slowly enough to follow one with your
// eyes. A drop turns the world upside down: the bright sky is in its lower half.
Shader "SolAR/Methane Rain"
{
    Properties
    {
        _Sky("Light of the sky", Color) = (1, .66, .30, 1)
        _Ground("Light of the ground", Color) = (.20, .09, .035, 1)
        _Size("Half as large as a drop, in metres", Float) = .0092
        _Speed("How fast it falls, in metres per second", Float) = 1.6
        _High("Where it comes into sight, above the ground (metres)", Float) = 6.5
        _Thin("Smallest half size, for every metre away", Float) = .00115
        [HideInInspector] _Clock("Seconds since it began", Float) = 0
        [HideInInspector] _End("When the last drops start", Float) = 1000000
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-40" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Sky;
                half4 _Ground;
                float _Size;
                float _Speed;
                float _High;
                float _Thin;
                float _Clock;
                float _End;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;    // Where it lands
                float3 drop : TEXCOORD0;         // The corner of the square, from -1 to 1, and its own number from 0 to 1
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 spot : TEXCOORD0;         // The place in the drop, and how much of it there is
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float number = input.drop.z;
                float time = _High / _Speed;
                float turn = _Clock / time + number;
                // A drop that was in the air already when the rain began doesn't count, or it would come out of nothing
                float began = (floor(turn) - number) * time;
                float isFalling = step(0, began) * step(began, _End);
                float3 middle = TransformObjectToWorld(input.positionOS.xyz + float3(0, (1 - frac(turn)) * _High, 0));
                float3 toEyes = BetweenTheEyes() - middle;
                float far = length(toEyes);
                toEyes /= far;
                float3 right = normalize(cross(float3(0, 1, 0), toEyes) + float3(1e-4, 0, 0));
                float3 up = cross(toEyes, right);
                // Large drops are a bit flat, and they tremble
                float wide = 1.06 + .08 * sin(_Clock * 13 + number * 61);
                float size = max(_Size * (.75 + .5 * frac(number * 7.3)), far * _Thin);
                float3 position = middle + (right * (input.drop.x * wide) + up * (input.drop.y / wide)) * (size * isFalling);
                output.positionCS = TransformWorldToHClip(position);
                output.spot = float3(input.drop.xy, saturate(_Size / size));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half away = length(input.spot.xy);
                half cover = saturate((1 - away) / max(fwidth(away), .001h));
                half3 color = lerp(_Sky.rgb, _Ground.rgb, smoothstep(-.45h, .40h, input.spot.y + .35h * away * away));
                // Dark at the edge, and the brightest part of the sky as a small light on its upper side
                color *= 1 - .45h * smoothstep(.62h, .95h, away);
                color += _Sky.rgb * (.95h * smoothstep(.30h, .10h, length(input.spot.xy - half2(.30h, .44h))));
                return half4(color, cover * (.40h + .58h * input.spot.z));
            }
            ENDHLSL
        }
    }
}
