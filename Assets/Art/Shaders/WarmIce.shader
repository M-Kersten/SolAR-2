// Clear old ice beside the deck, with frost on it. Where a warm hand lies the frost goes away, and later cracks run through it from that spot.
Shader "SolAR/Warm Ice"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        _Deep("Inside", Color) = (.020, .085, .150, 1)
        _Light("Light that comes through", Color) = (.24, .52, .66, 1)
        _Frost("Frost", Color) = (.84, .88, .93, 1)
        _Sun("Way To The Sun", Vector) = (-.88, .20, .43, 0)
        _SunLight("Sunlight", Color) = (1, .93, .86, 1)
        _Hand("Where the hand lies, and how far its warmth has come (metres)", Vector) = (0, 0, 0, 0)
        _Warmth("Glow under the hand", Range(0, 1)) = 0
        _Crack("Cracks", Range(0, 1)) = 0
        _Glow("Pointed At", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);

            CBUFFER_START(UnityPerMaterial)
                half4 _Deep;
                half4 _Light;
                half4 _Frost;
                float4 _Sun;
                half4 _SunLight;
                float4 _Hand;
                half _Warmth;
                half _Crack;
                half _Glow;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                float2 edge : TEXCOORD0;        // How far from an edge of its face (metres)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float edge : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.normalWS = TransformObjectToWorldNormal(input.normalOS);
                output.positionCS = TransformWorldToHClip(output.positionWS);
                output.edge = input.edge.x;
                return output;
            }

            /// The picture on the side that the surface looks at
            half3 Around(float3 place, float3 normal, float size)
            {
                float3 much = abs(normal);
                float2 flat_ = much.y > .6 ? place.xz : much.x > much.z ? place.zy : place.xy;
                return SAMPLE_TEXTURE2D(_Noise, sampler_Noise, flat_ * size).rgb;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float3 normal = normalize(input.normalWS), view = normalize(GetCameraPositionWS() - input.positionWS);
                float3 place = input.positionWS;
                half3 near = Around(place, normal, 3.1), fine = Around(place, normal, 11);
                normal = normalize(normal + (half3(near.b, fine.b, near.g) - .5h) * .16h);

                // What is deeper in the ice moves behind its surface when the head moves
                float3 into = refract(-view, normal, .76);
                half3 first = Around(place + into * .05, normal, 4.3), second = Around(place + into * .16, normal, 2.2);
                half veils = smoothstep(.45h, .80h, first.b) * .55h + smoothstep(.40h, .85h, second.b) * .75h;
                half fresnel = pow(saturate(1 - dot(normal, view)), 4);
                float3 toSun = normalize(_Sun.xyz);
                half through = pow(saturate(dot(into, toSun) * .5 + .5), 3);
                half3 color = lerp(_Deep.rgb, _Light.rgb, saturate(veils * .75h + through * .35h));

                float3 fromHand = place - _Hand.xyz;
                float away = length(fromHand);
                half ragged = (near.b - .5h) * .05h + (fine.b - .5h) * .02h;
                half melted = _Hand.w > .001 ? smoothstep(_Hand.w, _Hand.w * .72 - .006, away + ragged) : 0;
                half ring = _Hand.w > .001 ? smoothstep(.022, 0, abs(away + ragged - _Hand.w)) : 0;

                // Frost: most on top and along the edges
                half frost = smoothstep(.36h, .74h, near.b * .5h + fine.b * .35h + .26h * saturate(normal.y) + .30h * exp(-input.edge * 38));
                frost = max(frost * .85h, .16h) * (1 - melted);
                half facing = saturate(dot(normal, toSun) * .8h + .2h);
                color = lerp(color, _Frost.rgb * (.20h + .80h * facing * _SunLight.rgb), frost);
                color += _Frost.rgb * (ring * .35h * (1 - frost));

                // Wet ice shines, frost doesn't
                half3 half_ = normalize(view + toSun);
                color += _SunLight.rgb * (pow(saturate(dot(normal, half_)), lerp(26, 210, melted)) * lerp(.30h, 1.5h, melted));
                color += half3(.16h, .20h, .27h) * fresnel;

                // The warmth of the hand
                half warm = exp(-away * away / (.0032 + _Hand.w * _Hand.w * .55)) * _Warmth;
                color += half3(.95h, .36h, .12h) * (warm * .55h);

                // Cracks from that spot outwards, at a few depths
                UNITY_BRANCH
                if (_Crack > 0)
                {
                    float3 across = normalize(cross(normal, float3(.31, .2, .93))), other = cross(normal, across);
                    float turn = atan2(dot(fromHand, across), dot(fromHand, other));
                    half lines_ = 0;
                    for (int i = 0; i < 3; i++)
                    {
                        float bend = (SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, float2(away * 1.9 + i * .37, i * .29), 0).b - .5) * 1.7;
                        float gap = abs(sin(turn * (1.5 + i * .5) + bend + i * 2.1)) * max(away, .012);
                        lines_ += smoothstep(.0055, .0010, gap) * (1 - i * .22);
                    }

                    lines_ *= smoothstep(0, .06, _Crack * .9 - away);
                    color = lerp(color, half3(.93h, .97h, 1), saturate(lines_) * .85h);
                }

                return half4(color * (1 + 1.6h * _Glow) + _Light.rgb * (_Glow * .35h), 1);
            }
            ENDHLSL
        }
    }
}
