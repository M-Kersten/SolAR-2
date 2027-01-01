// The parachute of Curiosity: thin cloth over a few rocks. The sun shines through it, and the wind lifts it now and then.
// How far every point goes in the wind is in the model, so here it only has to be mixed.
Shader "SolAR/Parachute"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        _Orange("Orange Strips", Color) = (.88, .47, .22, 1)
        _White("White Strips", Color) = (.88, .82, .74, 1)
        _Dust("Dust On Top", Color) = (.66, .43, .30, 1)
        _Sun("Sunlight", Range(0, 4)) = 1.7
        _FromSky("Light From Above", Color) = (.62, .44, .36, 1)
        _FromGround("Light From Below", Color) = (.40, .20, .12, 1)
        _Gust("Wind In It", Range(0, 1)) = 0
        [HideInInspector] _Hurry("How Much Further Its Two Waves Are, Because Of The Wind", Vector) = (0, 0, 0, 0)
        _Flutter("How Far A Loose Strip Waves (metres)", Float) = 0
        _Glow("Light Up", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Gale.hlsl"
            #include "Sunlight.hlsl"

            #define STRIPS 24
            // The cloth close to the rocks comes up later than its edge
            #define DELAY .8

            CBUFFER_START(UnityPerMaterial)
                half4 _Orange;
                half4 _White;
                half4 _Dust;
                half4 _FromSky;
                half4 _FromGround;
                half _Sun;
                float4 _Hurry;
                float _Gust;
                float _Flutter;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;       // around, and from the middle to the edge
                float2 way : TEXCOORD1;      // how far it goes in the wind: X and Y
                float2 wayAndLoose : TEXCOORD2; // Z, and how loose it hangs
                float2 blown : TEXCOORD3;    // its direction in the wind: X and Y
                float2 blownAhead : TEXCOORD4; // Z
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 uvAndLift : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS : TEXCOORD2;
                float2 onCloth : TEXCOORD3; // in metres
                half4 air : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float loose = input.wayAndLoose.y;
                float lift = smoothstep(0, 1, saturate(_Gust * (1 + DELAY) - DELAY * (1 - loose)));
                float3 rest = input.positionOS.xyz;
                float3 normal = normalize(lerp(input.normalOS, float3(input.blown, input.blownAhead.x), lift));
                float3 place = rest + float3(input.way, input.wayAndLoose.x) * lift;

                // It is never quite still. In a gust the waves run faster, and ParachuteView adds up how much further they are. Never multiply
                // the time itself with the wind: after some minutes every small change of the wind would throw the waves far ahead
                float ripple = sin(dot(rest.xz, float2(1.7, 1.1)) - _Time.y * 2.2 - _Hurry.x)
                    + .6 * sin(dot(rest.xz, float2(-1.2, 2.3)) - _Time.y * 3.1 - _Hurry.y);
                place += normal * (ripple * loose * (.018 + .11 * lift));

                // A narrow strip that is tied at one end waves from there to its loose end
                float along = input.uv.x * STRIPS;
                float phase = along * 2.3 - _Time.y * 3.4, second = along * 3.9 - _Time.y * 5.3 + rest.y * 4;
                place += normal * (_Flutter * loose * (sin(phase) + .4 * sin(second)));
                normal = normalize(normal - float3(WindWay.x, 0, WindWay.y) * (_Flutter * 7 * loose * (cos(phase) + .7 * cos(second))));

                output.positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.air = AirBetween(output.positionWS);
                output.normalWS = TransformObjectToWorldNormal(normal);
                output.uvAndLift = float3(input.uv, lift);
                output.onCloth = rest.xz;
                return output;
            }

            half4 Fragment(Varyings input, bool isFront : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Orange and white strips from the middle to the edge, with a seam in between
                float strip = input.uvAndLift.x * STRIPS;
                float toSeam = abs(frac(strip + .5) - .5);
                float pixel = max(fwidth(strip), 1e-4);
                half isWhite = saturate((abs(frac(strip * .5) - .5) - .25) * 2 / pixel + .5);
                half3 noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.onCloth / 5.3).rgb;
                half3 fine = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, input.onCloth / 1.3).rgb;
                half3 cloth = lerp(_Orange.rgb, _White.rgb, isWhite) * (.84h + .3h * fine.b);
                cloth *= 1 - .32h * saturate(1 - toSeam / max(.035, pixel)) * saturate(.5 / pixel);
                half dust = smoothstep(.34, .78, noise.r * .75h + fine.r * .25h) * (.72h - .3h * input.uvAndLift.z);
                cloth = lerp(cloth, _Dust.rgb, dust);

                half3 normal = normalize(input.normalWS) * (isFront ? 1 : -1);
                Light sun = SunOn(input.positionWS, normal);
                half toSun = dot(normal, sun.direction);
                // The light that comes through takes the color of the cloth along
                half3 light = sun.color * (_Sun * sun.shadowAttenuation) * (saturate(toSun) + saturate(-toSun) * .8h * (1 - dust) * cloth);
                light += Dusk(lerp(_FromGround.rgb, _FromSky.rgb, normal.y * .5h + .5h));
                half3 color = SoftWhite(cloth * (light + _Glow));
                return half4(color * input.air.a + input.air.rgb, 1);
            }
            ENDHLSL
        }
    }
}
