// Dust that is thrown up on a world without air: by a stone that hits the ground, or by a small meteorite. Nothing stops it and
// nothing carries it, so every bit flies in a clean arc and falls back, and no bit ever grows: that would be smoke, and smoke needs air. One mesh is one splash: a corner knows where its bit
// starts, how fast it goes and when, and the vertex shader does the rest.
Shader "SolAR/Thrown Dust"
{
    Properties
    {
        _Color("In the sunlight", Color) = (.80, .75, .69, .6)
        _FlashColor("The flash of a meteorite. A is how strong", Color) = (1, .95, .86, 0)
        _Gravity("Metres per second, faster every second", Float) = 3.7
        _Stretch("Longer in the direction that it goes, for every metre per second", Float) = .35
        [HideInInspector] _Passed("Seconds since the start", Float) = 0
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Color;
                half4 _FlashColor;
                float _Gravity;
                float _Stretch;
                float _Passed;
            CBUFFER_END

            /// A bit appears and lands softly. In seconds
            static const float Softly = .12;

            struct Attributes
            {
                /// Where the bit starts
                float4 positionOS : POSITION;
                /// How fast it goes, in metres per second
                float3 speed : NORMAL;
                /// This corner of its square, from -1 to 1, how large it is (metres), and how thick
                float4 corner : TEXCOORD0;
                /// When it starts and how long it flies (seconds), and 1 for the flash
                float3 time : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 corner : TEXCOORD0;
                half4 color : COLOR;
                half isFlash : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            /// With a square turned to each eye apart, the two eyes would see different dust
            float3 EyesInTheMiddle()
            {
                #if defined(USING_STEREO_MATRICES)
                return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
                #else
                return GetCameraPositionWS();
                #endif
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float passed = _Passed - input.time.x;
                bool isThere = passed > 0 && passed < input.time.y;
                float3 place = input.positionOS.xyz + input.speed * passed;
                place.y -= _Gravity * .5 * passed * passed;
                float part = saturate(passed / input.time.y);

                half thick = input.corner.w * saturate(passed / Softly) * saturate((input.time.y - passed) / Softly);
                float size = input.corner.z;
                output.color = half4(_Color.rgb, _Color.a * thick);
                if (input.time.z > .5)
                {
                    half left = 1 - part;
                    size = input.corner.z * (.6 + .4 * part);
                    output.color = half4(_FlashColor.rgb, _FlashColor.a * left * left);
                }

                // Turned to the eyes, and drawn out along its way: so a lot of bits together look like a curtain, and not like balls
                float3 middle = TransformObjectToWorld(place);
                float scale = length(float3(UNITY_MATRIX_M[0].x, UNITY_MATRIX_M[1].x, UNITY_MATRIX_M[2].x));
                float3 toEyes = normalize(EyesInTheMiddle() - middle);
                float3 along = TransformObjectToWorldDir(input.speed - float3(0, _Gravity * passed, 0), false);
                along -= toEyes * dot(along, toEyes);
                float fast = length(along);
                float3 up = fast > .01 ? along / fast : float3(0, 1, 0);
                float3 right = normalize(cross(up, toEyes));
                float2 half_ = size * float2(1, 1 + _Stretch * fast / scale * (input.time.z < .5));
                middle += (right * (input.corner.x * half_.x) + up * (input.corner.y * half_.y)) * (scale * isThere);
                output.positionCS = TransformWorldToHClip(middle);
                output.corner = input.corner.xy;
                output.isFlash = input.time.z;
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half spot = saturate(1 - dot(input.corner, input.corner));
                // A grain has an edge. Only the flash is soft
                half alpha = lerp(spot, spot * spot, input.isFlash) * input.color.a;
                return half4(input.color.rgb * alpha, alpha);
            }
            ENDHLSL
        }
    }
}
