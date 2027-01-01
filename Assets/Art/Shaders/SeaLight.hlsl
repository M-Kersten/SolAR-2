#ifndef SOLAR_SEA_LIGHT_INCLUDED
#define SOLAR_SEA_LIGHT_INCLUDED

// Light that the player brings to the bottom of the sea: a sunbeam on the seagrass, and a lamp in their hand. Water swallows red first, so
// everything down there looks grey and blue. The lamp is close by, and so its red still gets there.

#include "MirrorLight.hlsl"

/// The middle of the sunbeam on the grass, and in W how bright it is. Set by SeaGrassView
float4 _GrassSun;
/// How wide that is, in metres
static const float GrassSunReach = 1.9;

/// How much of every colour the lamp has, and how much of it is gone after a metre of water: most of the red. In real water that is a lot more,
/// and then nothing would be left of it on the rocks
static const half3 LampColor = half3(2.9h, 2.4h, 2.25h);
static const half3 LampLost = half3(.215h, .125h, .115h);

/// The light of the lamp at a place. It comes from the hand of the player, like that of the mirror on Mercury, but it is a lot wider
half3 LampInSea(float3 positionWS)
{
    float aside = AsideOfMirrorLight(positionWS);
    half spot = 1 - smoothstep(.16, .36, aside);
    half glow = saturate(1 - aside / .62);
    half away = distance(positionWS, _MirrorPlace.xyz);
    return LampColor * exp(-LampLost * away) * ((spot * .92h + glow * glow * .10h) * _MirrorPlace.w * smoothstep(13, 6, away));
}

/// How much brighter the grass gets in the sunbeam. Its edge is soft, because the waves above it bend the light
half3 SunOnGrass(float3 positionWS)
{
    float2 away = (positionWS.xz - _GrassSun.xz) / GrassSunReach;
    half inside = saturate(1 - dot(away, away));
    return half3(1.8h, 1.95h, .95h) * (inside * inside * _GrassSun.w);
}

/// @param painted How it looks in the blue light that is left at this depth
/// @param lit The same place, painted without water and with a lamp
half3 InSeaLight(half3 painted, half3 lit, float3 positionWS)
{
    half3 lamp = LampInSea(positionWS);
    // The eye gets used to the bright spot, so the blue in it is not as strong any more
    return painted * (1 + SunOnGrass(positionWS)) * (1 - .45h * saturate(lamp.g)) + lit * lamp;
}

#endif
