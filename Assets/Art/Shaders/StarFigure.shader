// Somebody in the night sky, made of starlight. They look like a figure in an old star atlas: thin lines that are wider where there
// is more light, like in an engraving, and in between them small stars. It is the real model, so they can move and look around.
// The same model is drawn twice. The first time only its depth, or the back of somebody would shine through their front.
Shader "SolAR/Star Figure"
{
    Properties
    {
        [MainTexture][NoScaleOffset] _Skin("Relief (RG) Eyes (B) Paint (A)", 2D) = "grey" {}
        _Ink("Starlight", Color) = (.75, .86, 1, 1)
        _EyeColor("Eyes", Color) = (1, .78, .45, 1)
        _Dark("How Much Sky They Hide", Range(0, 1)) = .55
        _Lines("Lines In The Engraving", Float) = 46
        _Bend("How Much Those Follow The Shape", Range(0, 12)) = 5
        [Toggle(_LED)] _HasLed("Eyes In LEDs (the robot)", Float) = 0

        [Header(First only the depth)]
        [Enum(Off, 0, On, 1)] _Depth("Writes Depth", Float) = 0
        [Enum(Nothing, 0, Everything, 14)] _Channels("Writes Color", Float) = 14
        [Enum(Both Sides, 0, Front, 2)] _Cull("Shows", Float) = 2

        [HideInInspector] _Middle("Middle", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Right("Right", Vector) = (1, 0, 0, 0)
        [HideInInspector] _Up("Up", Vector) = (0, 1, 0, 0)
        [HideInInspector] _Reveal("Reveal", Float) = 1
        [HideInInspector] _Glow("Glow", Float) = 0
        [HideInInspector] _LeftEye("Left Eye", Vector) = (10.4, 0, 5.8, 7.8)
        [HideInInspector] _LeftLids("Left Lids", Vector) = (20, 0, -20, 0)
        [HideInInspector] _RightEye("Right Eye", Vector) = (-10.4, 0, 5.8, 7.8)
        [HideInInspector] _RightLids("Right Lids", Vector) = (20, 0, -20, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask [_Channels]
            ZWrite [_Depth]
            ZTest LEqual
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local _LED
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            /// Small, because they are far away. The script pack_star_skins.py makes it out of the real skin
            TEXTURE2D(_Skin);
            SAMPLER(sampler_Skin);

            CBUFFER_START(UnityPerMaterial)
                half4 _Ink;
                half4 _EyeColor;
                float4 _Middle;
                float4 _Right;
                float4 _Up;
                float4 _LeftEye;
                float4 _LeftLids;
                float4 _RightEye;
                float4 _RightLids;
                half _Dark;
                float _Lines;
                float _Bend;
                half _Depth;
                half _Channels;
                half _Reveal;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float4 tangentOS : TANGENT;
                float2 uv : TEXCOORD0;
                float2 screen : TEXCOORD1; // the place on the face of the robot, in LEDs
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 uv : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float4 tangentWS : TEXCOORD2;
                float3 viewWS : TEXCOORD3;
                /// Where this is in the figure as the player sees it: its edge is about 1 from the middle
                float2 place : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(positionWS);
                output.uv = float4(input.uv, input.screen);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.tangentWS = float4(TransformObjectToWorldDir(input.tangentOS.xyz), input.tangentOS.w * GetOddNegativeScale());
                output.viewWS = GetWorldSpaceNormalizeViewDir(positionWS);
                float3 fromMiddle = positionWS - _Middle.xyz;
                output.place = float2(dot(fromMiddle, _Right.xyz), dot(fromMiddle, _Up.xyz));
                return output;
            }

            float2 Hash(float2 cell)
            {
                float3 p = frac(float3(cell.xyx) * float3(.1031, .1030, .0973));
                p += dot(p, p.yzx + 33.33);
                return frac((p.xx + p.yz) * p.zy);
            }

            /// Small stars all over the figure. Each of them twinkles in its own time
            half SmallStars(float2 place)
            {
                float2 scaled = place * 26, cell = floor(scaled);
                float2 random = Hash(cell);
                float2 off = scaled - cell - (.2 + .6 * random);
                half twinkle = .55h + .45h * sin(_Time.y * (1.4 + 2 * random.x) + random.y * 6.28);
                return step(.52, Hash(cell + 7.7).x) * exp(-dot(off, off) * 95) * twinkle;
            }

            /// The edge of an eye of the robot, in LEDs. Below zero is inside. The same as in Mascot.shader
            float EyeEdge(float2 position, float4 eye, float4 lids)
            {
                position -= eye.xy;
                float2 scaled = position / eye.zw;
                float size = length(scaled);
                float whole = size * (size - 1) / max(length(scaled / eye.zw), 1e-3);
                float top = position.y - lids.x - lids.y * position.x;
                float bottom = lids.z + lids.w * (1 - scaled.x * scaled.x) - position.y;
                return max(whole, max(top, bottom));
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // It comes out of the dark from the middle, with a bright edge
                float front = _Reveal * 1.9 - length(input.place) - .14 * sin(input.place.x * 9 + 3 * sin(input.place.y * 7));
                clip(front);
                UNITY_BRANCH
                if (_Depth > .5h)
                    return 0;

                half shown = smoothstep(0, .3, front);
                half edge = exp(-front * front * 70) * saturate(4 - 4 * _Reveal);

                half4 skin = SAMPLE_TEXTURE2D(_Skin, sampler_Skin, input.uv.xy);
                float3 relief = float3(skin.rg * 2 - 1, 0);
                relief.z = sqrt(saturate(1 - dot(relief.xy, relief.xy)));
                float3 bitangent = cross(input.normalWS, input.tangentWS.xyz) * input.tangentWS.w;
                float3 normal = normalize(relief.x * input.tangentWS.xyz + relief.y * bitangent + relief.z * input.normalWS);
                float3 toPlayer = normalize(input.viewWS);
                // In a mirror the inside of the model is its outside
                normal *= dot(normal, toPlayer) < 0 ? -1 : 1;

                float3 right = normalize(_Right.xyz), up = normalize(_Up.xyz);
                half3 turned = half3(dot(normal, right), dot(normal, up), dot(normal, toPlayer));
                half rim = 1 - saturate(turned.z);
                rim *= rim;
                // The light comes from above on the left, like in every engraving
                half light = saturate(dot(turned, half3(-.42h, .62h, .66h)));
                half tone = saturate((.12h + .88h * light) * skin.a + .5h * rim);

                // The lines follow the shape. Where they get too fine to see, only their grey is left
                float along = (input.place.y + input.place.x * .22) * _Lines + turned.y * _Bend + turned.x * _Bend * .4;
                float between = abs(frac(along) - .5) * 2;
                float pixel = max(fwidth(along) * 2, 1e-3);
                half engraved = saturate((tone - between) / pixel + .5);
                engraved = lerp(engraved, tone, smoothstep(.7, 1.6, pixel));

                half strength = 1 + _Glow;
                half3 starlight = _Ink.rgb * (engraved * .34h + tone * .10h + rim * .42h) * strength;
                starlight += lerp(_Ink.rgb, 1, .5h) * SmallStars(input.place) * (.35h + tone) * 1.5h * strength;
                starlight = lerp(starlight, _EyeColor.rgb * 1.25h, skin.b);
                #if defined(_LED)
                if (input.uv.z > -500)
                {
                    float distance = min(EyeEdge(input.uv.zw, _LeftEye, _LeftLids), EyeEdge(input.uv.zw, _RightEye, _RightLids));
                    half eye = saturate(.5 - distance / max(fwidth(distance), 1e-3));
                    starlight = lerp(starlight * .3h, _EyeColor.rgb * 1.2h, eye) + _EyeColor.rgb * exp(-max(distance, 0) * .3) * .12h;
                }
                #endif
                return half4(starlight * shown + _Ink.rgb * edge * .8h, _Dark * shown);
            }
            ENDHLSL
        }
    }
}
