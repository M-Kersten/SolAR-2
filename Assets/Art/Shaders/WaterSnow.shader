// Loose plates of ice, as thin as paper, that float up in the water below the ice of Europa. They turn over slowly, and each of them flashes when it
// throws the light of a lantern back. In one mesh: every square knows its own middle and its own chance. They come to the light of a drawing.
Shader "SolAR/Water Snow"
{
    Properties
    {
        [HDR] _Color("In the light of the lanterns", Color) = (.9, .95, 1, 1)
        _Lost("How much red, green and blue is gone after a metre", Color) = (.085, .028, .019, 0)
        _Size("As wide as a plate, in metres", Float) = .02
        _Rise("How fast they go up, in metres per second", Float) = .035
        _Box("They come back in a box of this size, around its middle", Vector) = (3, 2, 2, 0)
        _Shine("How strong they flash", Range(0, 4)) = 1.4
        _Glow("Pointed At", Range(0, 1)) = 0
        [HideInInspector] _Pen("Where there is light to come to", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-35" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" "DisableBatching" = "True" }

        Pass
        {
            Blend One One
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _Lost;
                float _Size;
                float _Rise;
                float4 _Box;
                half _Shine;
                half _Glow;
                float4 _Pen;
            CBUFFER_END

            struct Attributes
            {
                /// The middle of the plate, from -.5 to .5
                float4 positionOS : POSITION;
                /// Its corner, and two numbers by chance
                float4 corner : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 corner : TEXCOORD0;
                half3 light : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float one = input.corner.z, two = input.corner.w;
                float time = _Time.y;
                float3 part = input.positionOS.xyz + .5;
                part.y = frac(part.y + time * _Rise * lerp(.5, 1.5, one) / _Box.y);
                // Not suddenly there: soft at the bottom and the top of the box
                half there = saturate(part.y * 6) * saturate((1 - part.y) * 6);
                float3 place = (part - .5) * _Box.xyz;
                place.xz += .06 * float2(sin(time * .31 + one * 40), cos(time * .27 + two * 40));
                float3 middle = TransformObjectToWorld(place);
                float3 toPen = _Pen.xyz - middle;
                half called = _Pen.w * exp(-dot(toPen, toPen) * 5);
                middle += toPen * (called * .55 * one);

                // It turns over, so sometimes it throws the light to your eyes
                float turn = time * lerp(.35, 1.3, two) + one * 40, tip = time * lerp(.25, .9, one) + two * 40;
                float3 flat = float3(cos(turn), .4 * sin(tip), sin(turn));
                float3 long_ = normalize(cross(flat, float3(sin(tip), cos(tip), .2)));
                flat = normalize(cross(long_, normalize(flat)));
                float2 size = _Size * float2(lerp(.35, 1, one), lerp(.5, 1.2, two));
                float3 positionWS = middle + (flat * input.corner.x * size.x + long_ * input.corner.y * size.y);
                float3 toEyes = GetCameraPositionWS() - middle;
                float away = length(toEyes);
                half facing = abs(dot(normalize(cross(flat, long_)), toEyes / max(away, .01)));
                half flash = facing * facing;
                flash *= flash * flash * flash;
                output.positionCS = TransformWorldToHClip(positionWS);
                output.corner = input.corner.xy;
                output.light = _Color.rgb * exp(-_Lost.rgb * away * 2) * ((.10h + _Shine * flash) * (1 + 2.5h * _Glow) + called * 1.6h) * there * saturate(away * 2 - .8);
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // Six straight sides
                float2 at = abs(input.corner);
                half edge = max(at.x * .866 + at.y * .5, at.y);
                return half4(input.light * smoothstep(.86, .74, edge) * (.65h + .5h * edge), 0);
            }
            ENDHLSL
        }
    }
}
