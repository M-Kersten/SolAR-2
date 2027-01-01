// A crack that runs over the ground, away from the player. It is a strip along its way. What is seen in it depends on how deep the eye looks into it: first the
// wall of ice on the other side, and below that nothing.
Shader "SolAR/Open Crack"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        _Edge("Broken ice at the edge", Color) = (.70, .63, .63, 1)
        _Wall("The wall in the sunlight", Color) = (.30, .46, .60, 1)
        _Deep("Far below", Color) = (.004, .008, .016, 1)
        _Depth("How deep the eye gets, in half widths", Float) = 3.2
        _Reach("How far it has come (metres)", Float) = 0
        _Open("How far it is open", Range(0, 1)) = 1
        _Shine("Light from below", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-90" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Edge;
                half4 _Wall;
                half4 _Deep;
                float _Depth;
                float _Reach;
                half _Open;
                half _Shine;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 aside : NORMAL;          // Across the crack, level
                float3 place : TEXCOORD0;       // Across from -1 to 1, metres along, half its width in metres
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 place : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 aside : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.aside = TransformObjectToWorldDir(input.aside);
                output.place = input.place;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float across = input.place.x, along = input.place.y, half_ = max(input.place.z, .01);
                float passed = _Reach - along;
                // Far away one point of the picture is many jags, and those would flicker
                float fine = saturate(1 - fwidth(along) * 1.2);
                half jags = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(along * .21 / max(half_, .2), across > 0 ? .31 : .77)).b * .7h + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(along * .83 / max(half_, .2), across > 0 ? .13 : .59)).b * .3h;
                jags = lerp(.5h, jags, half(fine));
                float opened = _Open * saturate(passed * .22 + .05) * step(0, passed);
                float border = opened * (.34 + .62 * jags);
                float inside = border - abs(across);
                float soft = max(fwidth(across), .012);
                half hole = smoothstep(-soft, soft, inside);
                // Splinters beside it
                half splinters = smoothstep(-.30, 0, inside) * (1 - hole) * smoothstep(.45h, .75h, jags + .22h) * step(.001, opened);

                float3 look = normalize(input.positionWS - GetCameraPositionWS());
                float slope = dot(look, normalize(input.aside)) / max(-look.y, .06);
                // Where the line of the eye meets the wall on the other side, in half widths below the edge
                float toWall = (sign(slope) * border - across) / (abs(slope) > .02 ? slope : .02);
                half down = saturate(half(toWall / _Depth));
                half grain = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, float2(along * .5, toWall * .35)).g;
                half3 wall = lerp(_Wall.rgb * (.55h + .8h * grain), _Deep.rgb, sqrt(down));
                wall += half3(.55h, .42h, .36h) * (_Shine * down * (1 - down) * 1.6h);
                half cover = saturate(hole + splinters * .8h);
                return half4(lerp(_Edge.rgb, wall, hole / max(cover, .01h)) * cover, cover);
            }
            ENDHLSL
        }
    }
}
