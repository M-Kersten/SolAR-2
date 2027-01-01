#ifndef SOLAR_CONTACT_SHADE_INCLUDED
#define SOLAR_CONTACT_SHADE_INCLUDED

// Less light from the sky gets to the ground under something that stands on it. That dark spot tells the eyes that the two touch. The ground
// thinks that everything is a ball: its middle in xyz, its radius in w. ContactShadeView sets them.

#define MOST_CONTACTS 6
float4 _Contacts[MOST_CONTACTS];
/// How many there are now. Most of the time none are close, and then this costs nothing
float _ContactCount;
/// A ball around all of them, as far as they make anything darker: its middle in xyz, and its radius squared in w
float4 _ContactReach;

/// How dark it gets right under a ball. Some light still comes from the ground around it
#define UNDER_A_BALL .75

/// The part of the light from all sides that a ball takes away from the ground under it
half ShadeOf(float4 ball, float3 positionWS)
{
    float3 toBall = ball.xyz - positionWS;
    float closeness = rsqrt(dot(toBall, toBall) + 1e-4);
    float size = ball.w * closeness;
    return saturate(toBall.y * closeness * size * size);
}

/// What is left of the light from all sides, on ground that lies about flat
half ContactShade(float3 positionWS)
{
    half left = 1;
    float3 way = positionWS - _ContactReach.xyz;
    UNITY_BRANCH
    if (dot(way, way) < _ContactReach.w)
    {
        int count = min((int)_ContactCount, MOST_CONTACTS);
        for (int i = 0; i < count; i++)
            left *= 1 - UNDER_A_BALL * ShadeOf(_Contacts[i], positionWS);
    }

    return left;
}

#endif
