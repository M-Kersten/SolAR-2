// The river and the lake of Gale crater, that dried up more than three billion years ago. The skin of the water knows how
// high the ground under it is (UV X), so it knows how deep it is, and how far along the river it is (UV Y).
Shader "SolAR/Gale Water"
{
    Properties
    {
        [Toggle(_LAKE)] _IsLake("It is a lake", Float) = 0
        [NoScaleOffset] _Day("Sky", 2D) = "grey" {}
        [NoScaleOffset] _Night("Sky in the evening", 2D) = "grey" {}
        [Normal][NoScaleOffset] _Waves("Waves", 2D) = "bump" {}
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #pragma shader_feature_local _LAKE
            #include "Gale.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_Waves);
            SAMPLER(sampler_Waves);

            /// All set by RiverWaterView: how far the river has come, how high the lake is, and three stones that lie in it
            float _RiverFront;
            float _LakeLevel;
            float4 _StonesInWater[3];

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float ground : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                #if defined(_LAKE)
                place.y = _LakeLevel - .012;
                #else
                // It gets deeper behind the front
                place.y = lerp(input.uv.x - .06, place.y, 1 - smoothstep(_RiverFront - 7, _RiverFront, input.uv.y));
                #endif
                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.ground = input.uv.x;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float deep = input.positionWS.y - input.ground;
                clip(deep);

                float3 toEye = GetCameraPositionWS() - input.positionWS;
                float away = length(toEye);
                toEye /= away;
                float time = _Time.y;

                #if defined(_LAKE)
                float2 flow = input.positionWS.xz / 3.1;
                float2 first = flow + time * float2(.030, -.018), second = flow.yx * 1.63 + time * float2(-.026, .034);
                half high = .20h * exp(-away / 60) + .045h, rush = .30h;
                #else
                // Along the river
                float2 way = float2(-.5, .866);
                float2 flow = float2(dot(input.positionWS.xz, way) - time * 1.15, dot(input.positionWS.xz, float2(way.y, -way.x)) * 1.7) / 2.3;
                float2 first = flow + time * float2(.02, -.03), second = flow * 1.57 + time * float2(.11, .04);
                half high = .38h * exp(-away / 26) + .07h, rush = 1;
                #endif

                half2 bumps = UnpackNormal(SAMPLE_TEXTURE2D(_Waves, sampler_Waves, first)).xy + UnpackNormal(SAMPLE_TEXTURE2D(_Waves, sampler_Waves, second)).xy;
                float3 normal = normalize(float3(bumps.x * high, 1, bumps.y * high));
                float3 mirrored = reflect(-toEye, normal);
                mirrored.y = abs(mirrored.y) + .01;
                mirrored = normalize(mirrored);

                half grazing = 1 - saturate(dot(normal, toEye));
                half mirror = .03h + .97h * grazing * grazing * grazing * grazing * grazing;
                Light sun = GetMainLight();
                // Not half: so close to 1 the headset has too few steps for such a high power
                float toSun = saturate(dot(mirrored, sun.direction));
                half glint = pow(toSun, 420) * 5 + pow(toSun, 40) * .25;

                half3 bubbles = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, flow * .9 + time * .01).rgb;
                half bubble = bubbles.b * .8h + bubbles.g * .2h;
                half foam = smoothstep(.05, 0, deep) * smoothstep(.35, .62, bubble);
                #if !defined(_LAKE)
                foam = max(foam, smoothstep(.10, .02, deep) * smoothstep(.30, .55, bubble));
                foam = max(foam, smoothstep(.62, .95, bubble) * .16h);
                #endif
                for (int i = 0; i < 3; i++)
                {
                    float fromStone = distance(input.positionWS.xz, _StonesInWater[i].xz);
                    foam = max(foam, smoothstep(.62, .40, fromStone) * smoothstep(.40, .75, bubble) * rush);
                }

                half3 body = Dusk(lerp(half3(.16, .15, .10), half3(.025, .085, .095), smoothstep(0, .55, deep)));
                half3 color = lerp(body, GaleSky(mirrored, 1.5), mirror) + glint * lerp(half3(1, .95, .9), half3(.8, .92, 1), _Evening);
                half alpha = max(mirror, smoothstep(0, .42, deep) * .84h + .12h) * smoothstep(0, .02, deep);
                foam = saturate(foam) * .8h;
                color = lerp(color, Dusk(half3(.86, .84, .80)), foam);
                half4 air = AirBetween(input.positionWS);
                color = color * air.a + air.rgb;
                return half4(color, saturate(max(alpha, foam) + glint));
            }
            ENDHLSL
        }
    }
}
