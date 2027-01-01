// The bank of smoke under a rocket. Every cloud is a picture that was painted six times, with light from another side each time.
// So the flame can light it from anywhere. A particle brings along where its middle is, how large it is, how it is turned, and how old
// it is: the older, the more of its thin parts are gone.
Shader "SolAR/Rocket Smoke"
{
    Properties
    {
        [NoScaleOffset] _FromRight("Light from the right (R), above (G), behind (B), thickness (A)", 2D) = "grey" {}
        [NoScaleOffset] _FromLeft("Light from the left (R), below (G), in front (B)", 2D) = "grey" {}
        _FlameColor("In the light of the flame", Vector) = (1.5, .78, .32, 0)
        _BurningColor("Still burning", Vector) = (1.5, .55, .12, 0)
        _HottestColor("Where it burns most, on top of that", Color) = (1.1, .72, .25, 0)
        _FloodColor("In the light of the floodlights", Vector) = (.62, .57, .48, 0)
        _NightColor("In the light of the moon", Vector) = (.062, .080, .120, 0)
        _Reach("How far the light of the flame comes, in metres", Float) = 17
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha, Zero One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "RocketLight.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _FlameColor;
                half4 _BurningColor;
                half4 _HottestColor;
                half4 _FloodColor;
                half4 _NightColor;
                float _Reach;
            CBUFFER_END

            TEXTURE2D(_FromRight);
            SAMPLER(sampler_FromRight);
            TEXTURE2D(_FromLeft);
            SAMPLER(sampler_FromLeft);

            struct Attributes
            {
                float4 positionOS : POSITION;
                half4 color : COLOR;         // How much it still burns, how much light of the floodlights, how bright, how thick
                float4 uvAndMiddle : TEXCOORD0;
                float4 rest : TEXCOORD1;     // The last number of the middle, the size, the turn, and a number of its own
                float age : TEXCOORD2;       // From 0 to 1
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half4 color : COLOR;
                float2 uv : TEXCOORD0;
                half3 fromRight : TEXCOORD1;
                half3 fromLeft : TEXCOORD2;
                half worn : TEXCOORD3;       // What is thinner than this is gone
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 middle = TransformObjectToWorld(float3(input.uvAndMiddle.zw, input.rest.x));
                float size = input.rest.y;
                float3 toPlayer = LaunchPlayerPosition() - middle;
                float distance = length(toPlayer);
                toPlayer /= distance;
                float3 level = normalize(cross(float3(0, 1, 0), -toPlayer) + float3(1e-4, 0, 0));
                float3 steep = cross(-toPlayer, level);
                float turnSine, turnCosine;
                sincos(input.rest.z, turnSine, turnCosine);
                float3 right = level * turnCosine + steep * turnSine;
                float3 up = steep * turnCosine - level * turnSine;
                float2 corner = (input.uvAndMiddle.xy - .5) * size;
                float3 position = middle + right * corner.x + up * corner.y;
                output.positionCS = TransformWorldToHClip(position);
                // A flat picture would be cut off where it goes into the ground. So its depth is that of the front of the cloud,
                // but never of something behind the player
                float4 front = TransformWorldToHClip(position + toPlayer * clamp(distance - 4, 0, size * .5));
                if (front.w > 1)
                    output.positionCS.z = front.z / front.w * output.positionCS.w;

                output.color = input.color;
                // Nobody stands in the smoke
                output.color.a *= saturate((distance - size * .5) / (size * .5 + 2));
                output.worn = half(.42 * input.age * sqrt(input.age));
                float cloud = floor(input.rest.w * 3.999);
                output.uv = (input.uvAndMiddle.xy + float2(fmod(cloud, 2), floor(cloud / 2))) * .5;

                // The light of the flame comes from one direction. Each of the six pictures gets its part of that. A flame is long,
                // so close to it there is light from the other sides too
                float3 toFlame = _FlamePlace.xyz - middle;
                float away = dot(toFlame, toFlame) / (_Reach * _Reach);
                toFlame = normalize(toFlame);
                float3 side = float3(dot(toFlame, right), dot(toFlame, up), dot(toFlame, toPlayer));
                float3 share = side * side;
                float3 one = float3(side.x > 0 ? share.x : 0, side.y > 0 ? share.y : 0, side.z < 0 ? share.z : 0);
                float strength = _FlamePlace.w / (1 + away);
                float around = .5 / (1 + away);
                output.fromRight = half3(lerp(one, 1 / 6.0, around) * strength);
                output.fromLeft = half3(lerp(share - one, 1 / 6.0, around) * strength);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half4 one = SAMPLE_TEXTURE2D(_FromRight, sampler_FromRight, input.uv);
                half4 other = SAMPLE_TEXTURE2D(_FromLeft, sampler_FromLeft, input.uv);
                // The pictures have the square root, which leaves more steps for faint light
                one.rgb *= one.rgb;
                other.rgb *= other.rgb;

                half flame = dot(one.rgb, input.fromRight) + dot(other.rgb, input.fromLeft);
                // The lamps and the moon stand above it, on the side of the player
                half lamps = one.g * .6h + other.b * .4h;
                half3 color = flame * _FlameColor.rgb + lamps * (input.color.g * _FloodColor.rgb + _NightColor.rgb);
                // Red at the edges where it is thin, and yellow in the middle. Its own folds stay visible in it
                half burning = input.color.r * input.color.r * saturate(one.a * 1.5h - .3h) * (.45h + 1.1h * other.g);
                color = color * input.color.b + _BurningColor.rgb * burning + _HottestColor.rgb * (burning * burning);
                half alpha = smoothstep(input.worn, input.worn + .62h, one.a) * input.color.a;
                return half4(color * alpha, alpha);
            }
            ENDHLSL
        }
    }
}
