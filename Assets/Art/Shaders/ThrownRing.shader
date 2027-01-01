// The lumps of ice and rock around young Uranus. All of them are one mesh, and each has its own round. When the planet falls over they get into a
// muddle, and then every lump goes along to the new equator in its own time. The object doesn't turn, and has the size of the planet.
Shader "SolAR/Thrown Ring"
{
    Properties
    {
        _Color("Color of rock", Color) = (.34, .30, .27, 1)
        _IceColor("Color of ice", Color) = (.80, .88, .90, 1)
        _Sun("Where the Sun is, seen from this object", Vector) = (0, 1, 0, 0)
        _Dark("Light on the side away from the Sun", Range(0, .3)) = .03
        _Axis("The north pole before the hit, seen from this object", Vector) = (0, 1, 0, 0)
        _Hinge("The line that the planet falls around, and how far, in radians (W)", Vector) = (0, 0, 1, 0)
        _Hit("Where the hit was, seen from this object, and how many seconds ago (W). Below 0: never", Vector) = (0, 0, -1, -1)
        _Speed("Radians in a second, one radius above the clouds", Float) = .16
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            ColorMask RGB

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Fire.hlsl"

            half3 _Color;
            half3 _IceColor;
            float3 _Sun;
            half _Dark;
            float3 _Axis;
            float4 _Hinge;
            float4 _Hit;
            float _Speed;

            struct Attributes
            {
                /// On a lump of 1 radius around its own middle
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// How far it is from the middle of the planet, where on its round, how high above the plane, and its size
                float4 orbit : TEXCOORD0;
                /// How late it goes along (0 to 1), was it thrown out by the hit (0 or 1), and two numbers for chance
                float4 chance : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3 normal : TEXCOORD0;
                half2 look : TEXCOORD1; // light of the Sun, heat
                half ice : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Turn(float3 arm, float3 axis, float angle)
            {
                float sine, cosine;
                sincos(angle, sine, cosine);
                return arm * cosine + cross(axis, arm) * sine + axis * (dot(axis, arm) * (1 - cosine));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float time = _Hit.w;
                bool isThrown = input.chance.y > .5;
                float3 anywhere = normalize(frac(input.chance.zww * float3(7.13, 13.7, 29.1)) - .5 + 1e-3);

                // The inner ones go round faster
                float angle = input.orbit.y - _Time.y * _Speed * pow(max(.5, input.orbit.x) * .5, -1.5);
                float3 ahead = normalize(cross(float3(1, 0, 0), _Axis)), side = cross(_Axis, ahead);
                float muddle = time < 0 ? 0 : smoothstep(0, 1.3, time) * exp(-max(0, time - 1.3) * .36);
                float3 place = (ahead * cos(angle) + side * sin(angle)) * input.orbit.x + _Axis * (input.orbit.z * (1 + 3 * muddle));
                float along = smoothstep(0, 1, (time - .4 - 2.2 * input.chance.x) / (2.6 + 2.2 * input.chance.z));
                place = Turn(place, _Hinge.xyz, _Hinge.w * along) + anywhere * (muddle * (.25 + .5 * input.chance.w));

                float size = input.orbit.w;
                half heat = 0;
                if (isThrown)
                {
                    float3 away = normalize(_Hit.xyz * 1.1 + anywhere);
                    float3 thrown = _Hit.xyz * .96 + away * (.55 + .7 * input.chance.w) * (1 - exp(-max(0, time) * 1.1)) * 1.7;
                    place = lerp(thrown, place, smoothstep(.9, 6.5, time + input.chance.z));
                    size *= step(0, time) * smoothstep(0, .3, time);
                    heat = exp(-max(0, time) * (.25 + .4 * input.chance.z));
                }

                // Nothing goes through the planet
                float height = length(place);
                place *= max(1, 1.03 / max(.01, height));

                float3 spin = Turn(input.positionOS.xyz, anywhere, _Time.y * (.3 + input.chance.w) + input.orbit.y);
                output.positionCS = TransformObjectToHClip(place + spin * size);
                output.normal = Turn(input.normalOS, anywhere, _Time.y * (.3 + input.chance.w) + input.orbit.y);
                float before = dot(place, _Sun);
                float beside = length(place - _Sun * before);
                output.look = half2(before < 0 ? smoothstep(.96, 1.04, beside) : 1, heat);
                output.ice = input.chance.w;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half light = saturate(dot(normalize(input.normal), _Sun)) * input.look.x;
                half3 color = lerp(_Color, _IceColor, input.ice * input.ice) * (_Dark + 1.35h * light);
                return half4(color + Fire(input.look.y), 1);
            }
            ENDHLSL
        }
    }
}
