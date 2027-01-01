// The rings of Saturn, seen from just above them: two thin sheets of ice with a gap in between. A small moon in the gap makes waves in both edges, and the
// ice streams through them. Whoever surfs there leaves a track.
// A corner of the mesh only knows where it is: X along the gap, Y how far into the ring, and in the texture coordinate which of the two rings it is.
// The triangles lie from far to near, because the ring lets some light through. It still hides what is drawn after it: the veil of the tunnel starts behind the
// highest line of the wave.
Shader "SolAR/Ring Sheet"
{
    Properties
    {
        [NoScaleOffset] _Lines("Colour of the ring, away from the gap. Alpha is ice", 2D) = "white" {}
        [NoScaleOffset] _Grain("Fine grain", 2D) = "grey" {}
        _Edges("Where the two edges are, across the gap (metres)", Vector) = (6.5, 42.5, 0, 0)
        _Sun("To the Sun, seen from this object", Vector) = (-.93, .29, -.23, 0)
        _Bright("Brightness in the sunlight", Float) = 1.0
        [HDR] _Fill("Light of the planet, in the shadows", Color) = (.075, .066, .049, 1)
        _Near("Loose close to the player: from and to (metres)", Vector) = (1.4, 6, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-95" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB
            ZWrite On
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "RingWaves.hlsl"

            TEXTURE2D(_Lines);
            SAMPLER(sampler_Lines);
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            /// The track of a surfboard, along the ice: how far into the ring it was (R), and how fresh it is (G). And the same for the line of a hand (BA).
            /// Set by RingTrack
            TEXTURE2D(_Track);
            SAMPLER(sampler_Track);

            /// Set by RingWakeView: how far into the ring the player is (X, metres), and how dark the shadow of their board is (Y)
            float4 _WakeHere;
            /// And where the hand of the player is in the ice: along the gap (X, metres), how far into the ring (Y), and how much (Z, 0 to 1)
            float4 _HandHere;

            /// Thick ice is blue inside. What comes out of it is white
            static const half3 InsideOfIce = half3(.26, .56, .95);

            CBUFFER_START(UnityPerMaterial)
                float4 _Edges;
                float4 _Sun;
                float4 _Near;
                half4 _Fill;
                half _Bright;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 ring : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                /// Along the gap, into the ring, which ring, and how far from the player
                float4 place : TEXCOORD0;
                /// How much of the sun gets there, how loose the ice is, and how thick: nobody looks through a wave
                half3 ice : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float isFar = input.ring.x;
                float2 place = input.positionOS.xy;
                float loose;
                float3 position = OnRing(place.x, place.y, isFar, _Edges.xy, loose);
                output.positionCS = TransformObjectToHClip(position);
                output.place = float4(place, isFar, distance(TransformObjectToWorld(position), GetCameraPositionWS()));
                output.ice = half3(SunOnIce(FaceOfRing(place.x, place.y, isFar, _Edges.xy, position), _Sun.xyz), loose, saturate(position.y * .8));
                return output;
            }

            /// A groove (X), and the ice that was in it on both sides (Y)
            half2 Groove(half aside)
            {
                return half2(exp(-aside * aside), exp(-(aside - 1.8h) * (aside - 1.8h) * 2));
            }

            /// What the board and the hand change to the colour of the ice
            half3 TracksAt(float2 place, float along)
            {
                float4 track = SAMPLE_TEXTURE2D_LOD(_Track, sampler_Track, float2(place.x / StreamLength, .5), 0);
                half2 board = Groove(abs(place.y - track.r) * 3.6) * track.g;
                // The picture is too coarse for a hand, so close behind it the line goes to where that is now
                float behind = _HandHere.x - along;
                float stored = smoothstep(.2, 1.3, behind);
                half2 hand = Groove(abs(place.y - lerp(_HandHere.y, track.b, stored)) * 23);
                hand *= lerp(_HandHere.z, track.a, stored) * smoothstep(-.06, .05, behind);
                half inside = saturate(board.x * .85h + hand.x * 1.1h);
                return lerp(1, InsideOfIce, inside) * (1 + .5h * board.y + .25h * hand.y);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                float depth = max(input.place.y, 0);
                half loose = input.ice.y;
                // The ice streams past, and the player and the waves stay where they are
                float2 place = float2(input.place.x + _Wake.w, input.place.y);
                // Far away the lines get closer together: the same as in ring_waves.py
                half4 ice = SAMPLE_TEXTURE2D(_Lines, sampler_Lines, float2(log2(1 + depth * .5) / 7.7211, .5));
                // Ice in clumps, drawn out along the ring because the inside goes faster
                half grain = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, place * float2(.02, .19)).r;
                half fine = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, place * float2(.17, .83) + .37).r;
                half lumps = grain * .55h + fine * .45h;
                half close = smoothstep(_Near.x, _Near.y, input.place.w);
                half light = input.ice.x * _Bright;
                half3 tracks = 1;
                if (input.place.z < .5)
                {
                    tracks = TracksAt(float2(place.x, depth), input.place.x);
                    // Of the board, just beside it
                    half2 aside = half2(input.place.x / 1.25, (depth - _WakeHere.x) / .42);
                    light *= 1 - _WakeHere.y * exp(-dot(aside, aside) * 1.4h);
                }
                half3 color = ice.rgb * (.55h + .9h * lumps) * (light + _Fill.rgb) * tracks;
                // At the edge and close to the player it is only loose ice
                half edge = smoothstep(0, .16h + .3h * loose, depth + (lumps - .5h) * .3h);
                half cover = ice.a * lerp(saturate((lumps - .12h) * 4.2h) * .96h, 1, close) * (1 - .25h * loose);
                cover = lerp(cover, 1, input.ice.z) * edge;
                return half4(color, cover);
            }
            ENDHLSL
        }
    }
}
