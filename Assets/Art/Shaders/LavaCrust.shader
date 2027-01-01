// Plates of crust on a lake of lava, as thick as a table is high. They drift from one shore to the other, rock a little, and now and then one
// tips over and sinks. A new one comes up in its place: still red, and it gets dark while it cools down.
// All plates are one mesh. Everything happens per corner, so it is one draw and costs the processor nothing.
Shader "SolAR/Lava Crust"
{
    Properties
    {
        [NoScaleOffset] _Lava("Cracks (R) Grain (G) Clouds (B)", 2D) = "grey" {}
        _Size("Metres In One Picture", Float) = 17
        _Middle("Middle Of The Lake In The Mesh (metres)", Vector) = (0, 0, 160, 0)
        _Shore("From The Middle To The Shore (metres)", Float) = 134
        _Field("Length Of The Field Of Plates (metres)", Float) = 300
        _Flow("Where The Lake Goes (metres per second, X and Z)", Vector) = (-.4, 0, -.2, 0)
        _Thick("How Thick A Plate Is (metres)", Float) = 1.6
        _Crust("Crust", Color) = (.020, .016, .014, 1)
        _OldCrust("Crust That Is Older", Color) = (.11, .085, .070, 1)
        _FromAbove("Light From Above", Color) = (.8, .5, .2, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "MoltenLake.hlsl"

            TEXTURE2D(_Lava);
            SAMPLER(sampler_Lava);

            CBUFFER_START(UnityPerMaterial)
                float4 _Middle;
                float4 _Flow;
                half4 _Crust;
                half4 _OldCrust;
                half4 _FromAbove;
                float _Size;
                float _Shore;
                float _Field;
                float _Thick;
            CBUFFER_END

            /// The shortest and the longest life of a plate, in seconds, and the part of it that sinking and coming up take
            static const float2 Life = float2(70, 160);
            static const float Turning = .07;

            struct Attributes
            {
                /// From the middle of the plate. Y: 0 = the top, -1 = the underside
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                /// The middle of the plate in the field: X along the stream, Y across
                float2 plate : TEXCOORD0;
                /// Two chances, the size of the plate in metres, and how far a corner is from the edge (0 to 1)
                float4 chance : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 place : TEXCOORD0;
                /// How high above the lava (metres), how warm the plate still is, and how far from its edge
                half3 state : TEXCOORD1;
                half4 light : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vertex(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float2 along = normalize(_Flow.xz);
                float2 across = float2(-along.y, along.x);
                float a = input.chance.x, b = input.chance.y, wide = input.chance.z;

                // The field is a belt that goes round, so a plate that leaves on one side comes back on the other
                float way = (frac(input.plate.x / _Field + frac(_Time.y * length(_Flow.xz) / _Field)) - .5) * _Field;
                float2 middle = along * way + across * input.plate.y;

                // The cracks open and close while the plates go. Close to the spring there is little crust
                float open = .5 + .5 * sin(middle.x * .047 + _Time.y * .05 + a * 2) * sin(middle.y * .039 - _Time.y * .037);
                float2 fromSpring = (middle - Spring) / SpringReach;
                float spring = exp(-dot(fromSpring, fromSpring) * 1.6);
                float shrink = 1 - .05 - .17 * open - .40 * spring;

                // Its life: it comes up at 0, and sinks at 1
                float life = frac(_Time.y / lerp(Life.x, Life.y, b) + a * 7.3);
                float up = smoothstep(0, Turning, life);
                float down = smoothstep(1 - Turning, 1, life);
                // Against the shore the plates are pushed under
                float pushed = smoothstep(_Shore - wide * .15, _Shore + wide * .5, length(middle));
                // Further on there is no lake, so there is nothing left of them
                shrink *= smoothstep(_Shore + wide * .3, _Shore - wide * .1, length(middle));
                float gone = max(max(1 - up, down), pushed);

                float3 corner = float3(input.positionOS.x * shrink, input.positionOS.y * _Thick, input.positionOS.z * shrink);
                float3 normal = input.normalOS;
                float turn = b * TWO_PI;
                float2 edge = float2(cos(turn), sin(turn));
                float tilt = .022 * sin(_Time.y * (.35 + .3 * a) + b * 20) + max(down, pushed * .3) * .34 - (1 - up) * .10;
                float reach = dot(corner.xz, edge);
                corner.y += reach * tilt;
                corner.xz -= edge * (normal.y * 0 + corner.y * tilt * .5);
                normal = normalize(normal - float3(edge.x, 0, edge.y) * tilt);
                corner.y += .10 * sin(_Time.y * .5 + a * 30) + .55 * _Thick - gone * (_Thick * 1.3 + abs(tilt) * wide * .42);

                float3 position = _Middle.xyz + float3(middle.x, 0, middle.y) + corner;
                float3 positionWS = TransformObjectToWorld(position);
                output.positionCS = TransformWorldToHClip(positionWS);
                // In the world this would stream, but it is a plate: the picture goes along with it
                output.place = (input.plate + input.positionOS.xz) / _Size;
                half warm = saturate(1 - (life - Turning * .4) * 5) * .95h + max(down, pushed * .3h) * .5h + spring * .45h;
                output.state = half3(corner.y, warm, input.chance.w);

                half3 view = normalize(BetweenTheEyes() - positionWS);
                half shine = pow(1 - saturate(dot(normal, view)), 3);
                half top = normal.y * .5h + .5h;
                output.light = half4(_FromAbove.rgb * (top * top + shine * .22h), distance(positionWS, BetweenTheEyes()));
                return output;
            }

            half4 Fragment(Varyings input) : SV_Target
            {
                half3 skin = SAMPLE_TEXTURE2D(_Lava, sampler_Lava, input.place).rgb;
                half height = input.state.x;
                half warm = input.state.y;

                half3 crust = lerp(_Crust.rgb, _OldCrust.rgb, saturate(skin.g * 1.5h - .25h + (skin.b - .5h) * .8h)) * input.light.rgb;
                // Fine cracks where you see that it is still hot inside. Its side is hot just above the lava, and its edge is lit by what is next to it
                half cracks = skin.r * skin.r;
                half heat = cracks * (.42h + warm) + warm * .55h;
                heat += saturate(1 - height * 1.15h) * (1.25h + .3h * skin.b) * saturate(1 - input.state.z * 1.3h);
                heat += saturate(1 - input.state.z * 7) * .22h + .30h * _LakePower * (cracks + .3h);
                half3 color = crust * (1 - .5h * cracks) + HeatColor(heat);
                return half4(ThroughHotAir(color, input.light.a), 1);
            }
            ENDHLSL
        }
    }
}
