#ifndef SOLAR_RING_LUMP_INCLUDED
#define SOLAR_RING_LUMP_INCLUDED

// One loose lump of ice: a square that turns to the player, and that gets the light of a lump. From two metres away nobody sees the difference.
// Lumps of the ring, of the tunnel and of what the surfboard throws up all look the same this way.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

TEXTURE2D(_Lump);
SAMPLER(sampler_Lump);

CBUFFER_START(UnityPerMaterial)
    float4 _Edges;
    float4 _Sun;
    half4 _Ice;
    half4 _Fill;
    half _Bright;
CBUFFER_END

struct LumpVaryings
{
    float4 positionCS : SV_POSITION;
    float2 spot : TEXCOORD0;
    /// Which way is right and up for this square, in the axes of the object
    half3 right : TEXCOORD1;
    half3 up : TEXCOORD2;
    half3 tone : TEXCOORD3;
    UNITY_VERTEX_OUTPUT_STEREO
};

/// The middle between both eyes, in the object. With the same square for both eyes it doesn't seem to turn
float3 EyesInObject()
{
    #if defined(USING_STEREO_MATRICES)
    float3 eyes = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    float3 eyes = GetCameraPositionWS();
    #endif
    return TransformWorldToObject(eyes);
}

/// @param corner From -1 to 1
/// @param number Its own, from 0 to 1. That decides which lump it is, how dark it is and how it tumbles
void ShowLump(inout LumpVaryings output, float3 middle, float2 corner, float size, float number, float tumbling)
{
    float3 toEyes = normalize(EyesInObject() - middle);
    float3 right = normalize(cross(float3(0, 1, 0), toEyes) + float3(1e-4, 0, 0));
    float3 up = cross(toEyes, right);
    float sine, cosine;
    sincos(number * 6.283 + _Time.y * (number - .5) * tumbling, sine, cosine);
    float3 turnedRight = right * cosine + up * sine, turnedUp = up * cosine - right * sine;
    output.positionCS = TransformObjectToHClip(middle + (turnedRight * corner.x + turnedUp * corner.y) * size);
    float kind = floor(number * 15.99);
    output.spot = (float2(fmod(kind, 4), floor(kind / 4)) + corner * .47 + .5) / 4;
    output.right = turnedRight;
    output.up = turnedUp;
    output.tone = _Ice.rgb * (.74 + .42 * frac(number * 7.7));
}

half4 LumpFragment(LumpVaryings input) : SV_Target
{
    half4 lump = SAMPLE_TEXTURE2D(_Lump, sampler_Lump, input.spot);
    half2 face = lump.rg * 2 - 1;
    half3 normal = input.right * face.x + input.up * face.y + cross(input.right, input.up) * sqrt(saturate(1 - dot(face, face)));
    half sun = dot(normal, _Sun.xyz);
    // Some light comes through the ice
    sun = max(sun, 0) + max(-sun, 0) * .22h;
    half3 color = input.tone * lump.b * (sun * _Bright + _Fill.rgb * (1.1h + .5h * normal.z));
    // One sample at the edge of a small lump is enough to see it
    half cover = saturate((lump.a - .5h) / max(fwidth(lump.a), .0001h) + .5h);
    clip(cover - .02h);
    return half4(color, cover);
}

#endif
