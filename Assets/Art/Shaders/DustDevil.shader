// A dust devil: a twister of dust in the crater. It is so thin that the player can stand in one. Its shape is a round sheet, one metre high and wide.
Shader "SolAR/Dust Devil"
{
    Properties
    {
        [NoScaleOffset] _Noise("Noise", 2D) = "grey" {}
        [MainColor] _Color("Dust", Color) = (.72, .55, .42, 1)
        _Speed("Rounds a second", Float) = .24
        _Seed("Which one", Float) = 0
        _Thick("How much dust", Range(0, 1)) = .55
        _Glow("Light Up", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-30" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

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
            #include "Gale.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                float _Speed;
                float _Seed;
                half _Thick;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                half2 facingAndNear : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 place = input.positionOS.xyz;
                place.x += .35 * sin(place.y * 4 + _Time.y * .5);
                place.z += .30 * cos(place.y * 5 + _Time.y * .4);
                float3 positionWS = TransformObjectToWorld(place);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = input.uv;
                output.facingAndNear.x = abs(dot(TransformObjectToWorldNormal(input.normalOS), GetWorldSpaceNormalizeViewDir(positionWS)));
                // Nothing passes right through the eyes of the player
                output.facingAndNear.y = smoothstep(.25, 1.4, distance(positionWS, GetCameraPositionWS()));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float high = input.uv.y;
                // Whole numbers around, or there would be a seam
                float2 place = float2(input.uv.x + _Time.y * _Speed + high * .8, high * .62 - _Time.y * .035 + _Seed);
                half noise = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place).r;
                // At its sides you look along the sheet, and there it fades
                half soft = pow(saturate(input.facingAndNear.x), 1.6h) * input.facingAndNear.y * smoothstep(1, .45, high) * smoothstep(0, .04, high);
                return half4(Dusk(_Color.rgb * (.75h + .6h * noise + _Glow)), smoothstep(.36, .72, noise) * soft * _Thick);
            }
            ENDHLSL
        }
    }
}
