// Lightning inside clouds, on a round sheet that floats between the deck and those clouds. Thin clouds let the light through, and thick ones stay dark in
// front of it. The light is worked out for where the clouds are, so both eyes see it there, and the deck stays in front of the sheet.
Shader "SolAR/Cloud Flash"
{
    Properties
    {
        [Toggle(_PAINTED)] _IsPainted("Those clouds are a painting. Or else the deck sails through them", Float) = 1
        [NoScaleOffset] _Painting("Painting (360 degrees)", 2D) = "grey" {}
        [NoScaleOffset] _Cover("How thick the clouds are in it (red)", 2D) = "white" {}
        [NoScaleOffset] _Noise("Lumps", 3D) = "grey" {}
        _LumpSize("Size of the picture with lumps (metres)", Float) = 9
        _Lumpy("How much those lumps are in front of the light, when the painting has none there", Range(0, 1)) = 0
        _Blur("How soft the light is: the small copy of the painting that says where it comes through", Range(0, 8)) = 3
        [NoScaleOffset] _Bolt("Bolt (red = the line, green = the light around it)", 2D) = "black" {}
        _Color("Color", Vector) = (1.5, 1.75, 2.6, 0)
        _BoltColor("Color of the bolt", Vector) = (2.6, 2.7, 3.2, 0)
        _Even("How much light comes through everywhere", Range(0, 1)) = .3
        _Away("How far away the clouds are (metres)", Float) = 30
        _SheetAway("How far away the sheet is (metres)", Float) = 9
        [HideInInspector] _Way("Where it strikes", Vector) = (0, 0, 1, 0)
        [HideInInspector] _Reach("From the middle to the edge, sideways and up (degrees), and how clear the bolt is", Vector) = (20, 12, 0, 0)
        [HideInInspector] _Strength("Strength", Float) = 0
        [HideInInspector] _Travelled("Travelled (metres)", Vector) = (0, 0, 0, 0)
    }

    SubShader
    {
        // After the soft edges of painted clouds, because it shines on those too
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-9" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            // Alpha decides how much of the room is visible with passthrough, so never write it
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma shader_feature_local_fragment _PAINTED
            #include "Painting.hlsl"

            TEXTURE2D(_Cover);
            SAMPLER(sampler_Cover);
            TEXTURE3D(_Noise);
            SAMPLER(sampler_Noise);
            TEXTURE2D(_Bolt);
            SAMPLER(sampler_Bolt);
            float _LumpSize;
            half _Lumpy;
            float _Blur;
            half3 _Color;
            half3 _BoltColor;
            half _Even;
            float _Away;
            float _SheetAway;
            float3 _Way;
            float3 _Reach;
            half _Strength;
            float3 _Travelled;

            // The sheet goes on a bit further than the light, which has no edge
            static const float Margin = 1.4;
            // The layers in the clouds that the deck sails through. The same as in CloudBank.shader
            static const float NearLayer = 5;
            static const float FarLayer = 9;

            struct Attributes
            {
                /// A flat round sheet, from -1 to 1
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float3 Sideways()
            {
                return normalize(cross(float3(0, 1, 0), _Way));
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 side = Sideways();
                float2 off = tan(radians(min(input.positionOS.xy * _Reach.xy * Margin, 80)));
                float3 way = normalize(_Way + side * off.x + cross(_Way, side) * off.y);
                output.positionWS = TransformObjectToWorld(float3(0, 0, 0)) + TransformObjectToWorldDir(way) * _SheetAway;
                output.positionCS = TransformWorldToHClip(output.positionWS);
                return output;
            }

            /// Where a line from the eye is, that far from the middle
            float3 PlaceAt(float3 from, float3 direction, float away)
            {
                float along = dot(from, direction);
                return from + direction * (sqrt(max(0, along * along - dot(from, from) + away * away)) - along);
            }

            half Brightness(half4 color)
            {
                return dot(color.rgb, half3(.2126h, .7152h, .0722h));
            }

            /// From 0 to 1: how much light comes through the clouds
            half Through(float3 from, float3 direction, float3 way)
            {
                #if defined(_PAINTED)
                // Folds are thinner than the heads next to them, and in daylight they are darker. Clouds spread the light, so it has no sharp edges: two
                // blurred copies of the painting say where it comes through, and the sharp one only brings back the small folds
                float2 place = PlaceInPainting(way);
                half sharp = Brightness(SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place));
                half here = max(Brightness(SAMPLE_TEXTURE2D_LOD(_Painting, sampler_Painting, place, _Blur)), .02h);
                half around = Brightness(SAMPLE_TEXTURE2D_LOD(_Painting, sampler_Painting, place, _Blur + 2.5));
                half fold = smoothstep(.8h, 1.45h, around / here);
                half through = lerp(_Even, 1, fold) * clamp(sharp / here, .55h, 1.5h) * SAMPLE_TEXTURE2D(_Cover, sampler_Cover, place).r;
                UNITY_BRANCH
                if (_Lumpy > 0)
                {
                    // The player looks at them from the side, so they are flat
                    half lump = SAMPLE_TEXTURE3D_LOD(_Noise, sampler_Noise, way * float3(1, 2.4, 1) * _Away / _LumpSize, 1.5).r;
                    through *= lerp(1, .10h + 1.35h * smoothstep(.92h, .12h, lump), _Lumpy);
                }

                return through;
                #else
                half far = SAMPLE_TEXTURE3D(_Noise, sampler_Noise, (PlaceAt(from, direction, FarLayer) + _Travelled) / _LumpSize).r;
                half near = SAMPLE_TEXTURE3D(_Noise, sampler_Noise, (PlaceAt(from, direction, NearLayer) + _Travelled) / _LumpSize).r;
                return lerp(1, _Even, smoothstep(.36h, .70h, far)) * (1 - .8h * smoothstep(.42h, .72h, near));
                #endif
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                float3 eye = GetCameraPositionWS();
                float3 direction = normalize(input.positionWS - eye);
                float3 from = eye - TransformObjectToWorld(float3(0, 0, 0));
                float3 way = normalize(TransformWorldToObjectDir(PlaceAt(from, direction, _Away)));

                float3 side = Sideways();
                float2 off = degrees(float2(atan2(dot(way, side), dot(way, _Way)), asin(clamp(dot(way, cross(_Way, side)), -1, 1)))) / _Reach.xy;
                half away = dot(off, off);
                half light = exp(-away * 2.6h) * smoothstep(Margin * Margin, 1, away);

                half through = Through(from, direction, way);
                half3 color = _Color * (light * through);
                UNITY_BRANCH
                if (_Reach.z > 0)
                {
                    half2 bolt = SAMPLE_TEXTURE2D(_Bolt, sampler_Bolt, saturate(off * .5 + .5)).rg * _Reach.z;
                    color += _BoltColor * (bolt.r * lerp(through, 1, .35h));
                    // Next to painted clouds there is only empty sky, and nothing can shine in that
                    #if defined(_PAINTED)
                    color += _Color * (bolt.g * through);
                    #else
                    color += _Color * (bolt.g * (.4h + .6h * through));
                    #endif
                }

                return half4(color * _Strength, 0);
            }
            ENDHLSL
        }
    }
}
