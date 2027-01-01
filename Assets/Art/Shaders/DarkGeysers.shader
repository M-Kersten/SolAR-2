// The geysers of Triton: dark dust in a gas that comes out of the ice, goes straight up for eight kilometres, and is then blown away in one long tail. All of
// them are one mesh, and everything in it knows its own way. A long sheet is the tail and the inside of the column. The column itself is made of clouds that were
// painted six times, with light from another side each time (see Rocket Smoke), so the sun lights them from where it is. Others roll away over the ground.
Shader "SolAR/Dark Geysers"
{
    Properties
    {
        [NoScaleOffset] _Noise("Clouds (B) and grain (G)", 2D) = "grey" {}
        [NoScaleOffset] _FromRight("Light from the right (R), above (G), behind (B), thickness (A)", 2D) = "grey" {}
        [NoScaleOffset] _FromLeft("Light from the left (R), below (G), in front (B)", 2D) = "grey" {}
        [HDR] _Lit("In the sunlight", Color) = (2.7, 2.1, 1.8, 1)
        _FromIce("Light from the ice below", Color) = (.17, .135, .135, 1)
        _Dark("On the other side", Color) = (.022, .018, .024, 1)
        _Sun("Way To The Sun", Vector) = (-.88, .20, .43, 0)
        _Wind("Where the tails go", Vector) = (.99, 0, .14, 0)
        _Grain("Size of a grain at one metre, in metres", Float) = .0021
    }

    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-60" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "ModelSun.hlsl"

            TEXTURE2D(_Noise);
            SAMPLER(sampler_Noise);
            TEXTURE2D(_FromRight);
            SAMPLER(sampler_FromRight);
            TEXTURE2D(_FromLeft);
            SAMPLER(sampler_FromLeft);

            CBUFFER_START(UnityPerMaterial)
                half4 _Lit;
                half4 _FromIce;
                half4 _Dark;
                float4 _Sun;
                float4 _Wind;
                float _Grain;
            CBUFFER_END

            // The same number as in GeyserView
            #define MOST_GEYSERS 8
            /// How long ago each of them began (X), and when it last blew a lot harder (Y). In seconds, and less than 0 is not yet
            float4 _Geysers[MOST_GEYSERS];

            // What it is a part of, as in the mesh
            #define SHEET 0
            #define CLOUD 1
            #define GROUND 2
            #define GRAIN 3

            /// At the far end of a tail, in seconds
            static const float Oldest = 46;
            /// After this many seconds a cloud has become a part of the tail
            static const float OldestCloud = 17;
            /// The clouds go up as fast as the gas that they stand for
            static const float Round = 12;
            /// Of what rolls over the ground
            static const float Rolls = 13;

            struct Attributes
            {
                float4 positionOS : POSITION;   // The hole where it comes out
                float4 place : TEXCOORD0;       // Across from -1 to 1, along from 0 to 1 or up from -1 to 1, its own number, and which part it is
                float4 size : TEXCOORD1;        // How high it comes, half its width up there, how fast its tail goes, how many seconds it needs to slow down
                float4 which : TEXCOORD2;       // Which geyser, how thick it is, and for a cloud when it starts in every round, from 0 to 1
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 place : TEXCOORD0;       // A sheet: across, age, number, 0. A cloud: its place on the picture, how worn it is, how thick
                float4 look : TEXCOORD1;        // A sheet: how long ago it started, how thick, the light from the side, the light from ahead
                float4 other : TEXCOORD2;       // A cloud: light from the right, above and behind (XYZ), and which part it is (W)
                float3 left : TEXCOORD3;        // A cloud: light from the left, below and in front
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hash(float n) { return frac(sin(n * 127.1) * 43758.5453); }

            /// Where the gas is that came out so many seconds ago
            float3 WayOf(float age, float4 size)
            {
                float blown = max(0, age - size.w * 1.1);
                return float3(0, size.x * (1 - exp(-age / size.w)), 0) + _Wind.xyz * (size.z * blown * blown / (blown + 2.5));
            }

            /// A sudden blast goes along with the gas as a thick ball. From 0 to 1
            float Ball(float age, float sinceBlast)
            {
                float away = (age - sinceBlast) / (.6 + .12 * max(sinceBlast, 0));
                return sinceBlast >= 0 ? exp(-away * away) : 0;
            }

            /// The front of a new column pushes against nothing at all, and still it looks like a head
            float Head(float age, float own) { return exp(-max(own - age, 0) / .5) * exp(-own / 9); }

            void Sheet(Attributes input, float2 since, float3 hole, float3 eyes, inout Varyings output, out float3 position)
            {
                float own = since.x, age = input.place.y * input.place.y * Oldest;
                float3 at = WayOf(age, input.size), along = normalize(WayOf(age + .05, input.size) - at);
                position = hole + at;
                float3 toEye = normalize(eyes - position);
                float3 side = cross(along, toEye);
                side /= max(length(side), 1e-3);
                float3 ahead = cross(side, along);
                float ball = Ball(age, since.y), slowed = 1 - exp(-age / (input.size.w * 1.5));
                float wide = input.size.y * (.10 + .75 * slowed) * (1 + .022 * age) * (1 + .5 * ball + .4 * Head(age, own));
                position += side * (input.place.x * wide);
                output.place = float4(input.place.x, age, input.place.z, 0);
                output.look = float4(own, input.which.y * (1 + .5 * ball), dot(side, _Sun.xyz), dot(ahead, _Sun.xyz));
            }

            /// A flat picture of a cloud that looks at the player
            void Picture(float2 corner, float3 middle, float size, float turn, float number, float3 eyes, inout Varyings output, out float3 position)
            {
                float3 toPlayer = normalize(eyes - middle);
                float3 level = normalize(cross(float3(0, 1, 0), -toPlayer) + float3(1e-4, 0, 0)), steep = cross(-toPlayer, level);
                float turnSine, turnCosine;
                sincos(turn, turnSine, turnCosine);
                float3 right = level * turnCosine + steep * turnSine, up = steep * turnCosine - level * turnSine;
                position = middle + (right * corner.x + up * corner.y) * (size * .5);
                float cloud = floor(Hash(number * 3.7) * 3.999);
                output.place.xy = (corner * .5 + .5 + float2(fmod(cloud, 2), floor(cloud / 2))) * .5;

                // The sun comes from one direction, and each of the six pictures gets its part of that
                float3 toSun = float3(dot(_Sun.xyz, right), dot(_Sun.xyz, up), dot(_Sun.xyz, toPlayer));
                float3 share = toSun * toSun;
                float3 one = float3(toSun.x > 0 ? share.x : 0, toSun.y > 0 ? share.y : 0, toSun.z < 0 ? share.z : 0);
                // The light from the ice comes from below, whichever way the picture is turned
                float2 down = float2(-dot(right, float3(0, 1, 0)), -dot(up, float3(0, 1, 0)));
                output.other.xyz = one * .94 + .01;
                output.left = (share - one) * .94 + .01;
                output.look.xy = down;
            }

            void Cloud(Attributes input, float2 since, float3 hole, float3 eyes, inout Varyings output, out float3 position)
            {
                float number = input.place.z, own = since.x, passed = frac(own / Round - input.which.z);
                float age = OldestCloud * pow(passed, 1.7);
                float ball = Ball(age, since.y), slowed = 1 - exp(-age / (input.size.w * 1.1));
                float size = input.size.y * (.34 + 1.75 * slowed) * (.8 + .4 * Hash(number * 1.9)) * (1 + .55 * ball + .55 * Head(age, own));
                float3 aside = float3(Hash(number * 5.3) - .5, .5 * (Hash(number * 8.9) - .5), Hash(number * 2.7) - .5) * (.55 * size);
                position = 0;
                Picture(input.place.xy, hole + WayOf(age, input.size) + aside, size, number * 7 + age * (Hash(number * 4.1) - .5) * .5, number, eyes, output, position);
                output.place.z = .20 + .34 * passed;
                output.place.w = own > age ? smoothstep(0, .03, passed) * smoothstep(1, .62, passed) * input.which.y : 0;
            }

            void Ground(Attributes input, float2 since, float3 hole, float3 eyes, inout Varyings output, out float3 position)
            {
                float number = input.place.z, passed = saturate((since.y >= 0 ? since.y : since.x) / Rolls);
                float turn = number * 6.2832, spread = 1 - exp(-passed * Rolls / 2.6);
                float size = input.size.y * (.30 + .75 * spread) * (.7 + .6 * Hash(number * 1.9));
                float3 middle = hole + float3(cos(turn), 0, sin(turn)) * (input.size.y * (.2 + 1.35 * spread) * (.6 + .6 * Hash(number * 5.1))) + float3(0, size * .24, 0);
                position = 0;
                Picture(input.place.xy, middle, size, number * 9 + passed * (Hash(number * 4.1) - .5) * 2, number, eyes, output, position);
                output.place.z = .22 + .55 * passed;
                output.place.w = since.x >= 0 ? smoothstep(0, .03, passed) * smoothstep(1, .35, passed) * .85 : 0;
            }

            /// A lump of dirty ice, thrown up like a stone
            void Grain(Attributes input, float2 since, float3 hole, float3 eyes, inout Varyings output, out float3 position)
            {
                float number = input.place.z, own = since.x, flight = 4 + 5 * Hash(number * 3.1), passed = frac(own / flight + Hash(number * 7.7)) * flight;
                float turn = number * 41, high = input.size.x * (.05 + .22 * Hash(number * 1.7)), part = passed / flight;
                position = hole + float3(cos(turn), 0, sin(turn)) * (input.size.y * (.2 + 1.7 * Hash(number * 5.3)) * part) + float3(0, high * 4 * part * (1 - part), 0);
                float3 toEye = eyes - position;
                float away = length(toEye);
                float3 right = normalize(cross(float3(0, 1, 0), toEye)), up = cross(toEye / away, right);
                float isThere = own > passed ? 1 : 0;
                position += (right * input.place.x + up * input.place.y) * (_Grain * away * (.4 + 1.2 * Hash(number * 9.3)) * isThere);
                output.place = float4(input.place.xy, 0, isThere);
                output.look = float4(.12 + .5 * Hash(number * 2.3), 0, 0, 0);
            }

            Varyings Vertex(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 hole = TransformObjectToWorld(input.positionOS.xyz), position;
                float2 since = _Geysers[(int)(input.which.x + .5)].xy;
                // Both eyes have to see the same clouds
                float3 eyes = BetweenTheEyes();
                int part = (int)(input.place.w + .5);
                if (part == SHEET)
                    Sheet(input, since, hole, eyes, output, position);
                else if (part == CLOUD)
                    Cloud(input, since, hole, eyes, output, position);
                else if (part == GROUND)
                    Ground(input, since, hole, eyes, output, position);
                else
                    Grain(input, since, hole, eyes, output, position);

                output.other.w = part;
                output.positionCS = TransformWorldToHClip(position);
                // One that nobody sees is no triangle at all
                if (since.x < 0 || part != SHEET && output.place.w <= .002)
                    output.positionCS = float4(0, 0, -1, 0);
                return output;
            }

            half Billows(float2 place, float drift)
            {
                half3 wide = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place * .31 + float2(drift, 0)).rgb;
                half3 thin = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, place * .93 - float2(drift * 1.7, 0)).rgb;
                return wide.b * .64h + thin.b * .36h;
            }

            half4 SheetColor(Varyings input)
            {
                float across = input.place.x, age = input.place.y, own = input.look.x;
                // The gas takes its billows along, so they belong to the moment that it came out
                float2 place = float2(across * .85 + input.place.z * .37, (_Time.y - age) * .22);
                float drift = _Time.y * .012;
                half billow = Billows(place, drift);
                // Towards the sun there may be another billow in front of it
                half inFront = Billows(place + float2(sign(input.look.z) * .07, .045), drift);

                half round = saturate(1 - half(across * across));
                // The front of it is torn, and more so when it is far away already
                half front = half(1.2 + .30 * age);
                half thick = round * (.42h + 1.05h * billow) * smoothstep(0, front, half(own - age) + (billow - .35h) * front * .6h);
                half cover = smoothstep(.17h, .62h, thick);
                // The older, the thinner
                cover = saturate(cover * half(exp(-age / 24)) * smoothstep(0, 1, half((Oldest - age) / 16)) * half(input.look.y));

                half light = saturate(half(across) * half(input.look.z) * .8h + sqrt(round) * half(input.look.w) * .8h + (billow - inFront) * 2.2h + .16h);
                half3 color = _Dark.rgb + _Lit.rgb * (light * (.12h + .42h * billow)) + _FromIce.rgb * .35h;
                return half4(color * cover, cover);
            }

            half4 CloudColor(Varyings input)
            {
                half4 one = SAMPLE_TEXTURE2D(_FromRight, sampler_FromRight, input.place.xy);
                half4 other = SAMPLE_TEXTURE2D(_FromLeft, sampler_FromLeft, input.place.xy);
                // The pictures have the square root, which leaves more steps for faint light
                one.rgb *= one.rgb;
                other.rgb *= other.rgb;
                half sun = dot(one.rgb, half3(input.other.xyz)) + dot(other.rgb, half3(input.left));
                half2 down = half2(input.look.xy);
                half below = (down.x > 0 ? one.r : other.r) * down.x * down.x + (down.y > 0 ? one.g : other.g) * down.y * down.y;
                half3 color = _Dark.rgb + _Lit.rgb * sun + _FromIce.rgb * below;
                half worn = half(input.place.z);
                half alpha = smoothstep(worn, worn + .42h, one.a) * half(input.place.w);
                return half4(color * alpha, alpha);
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                int part = (int)(input.other.w + .5);
                UNITY_BRANCH
                if (part == SHEET)
                    return SheetColor(input);
                UNITY_BRANCH
                if (part != GRAIN)
                    return CloudColor(input);

                half round = saturate(1 - dot(input.place.xy, input.place.xy));
                half much = smoothstep(0, .5h, round) * half(input.place.w);
                return half4((_Dark.rgb + _Lit.rgb * (half(input.look.x) * .5h)) * much, much);
            }
            ENDHLSL
        }
    }
}
