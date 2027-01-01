#ifndef SOLAR_MIRROR_LIGHT_INCLUDED
#define SOLAR_MIRROR_LIGHT_INCLUDED

// The spot of light that the player throws with something in their hand: the sun in the mirror of the robot, or the lamp on the bottom of the
// sea. SunMirrorView and DivingLampView set these for every shader that can catch it.

/// Where the light comes from. W is how bright it is: 0 when there is no mirror
float4 _MirrorPlace;
/// Where it goes. The length is 1
float3 _MirrorBeam;

/// The sine of the angle between the middle of the light and a place. The cosine has too few steps for such a small angle
float AsideOfMirrorLight(float3 positionWS)
{
    float3 direction = normalize(positionWS - _MirrorPlace.xyz);
    return dot(direction, _MirrorBeam) > 0 ? length(cross(direction, _MirrorBeam)) : 1;
}

/// How much of the light gets to a place: 1 in the spot, and a faint glow around it
half MirrorLight(float3 positionWS)
{
    float aside = AsideOfMirrorLight(positionWS);
    half spot = 1 - smoothstep(.060, .092, aside);
    half glow = saturate(1 - aside / .26);
    return max(spot, glow * glow * .07h) * _MirrorPlace.w;
}

/// The same for steam. The bright ground below it gives light too, so it shines far outside the spot
half MirrorLightInSteam(float3 positionWS)
{
    return saturate(1 - AsideOfMirrorLight(positionWS) / .34) * _MirrorPlace.w;
}

#endif
