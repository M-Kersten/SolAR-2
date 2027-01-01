#ifndef SOLAR_PLACE_LIGHT_INCLUDED
#define SOLAR_PLACE_LIGHT_INCLUDED

// The light that comes from all sides in a place: from its sky, its ground and its clouds. Whoever is there gets that light
// too, or they look like a sticker on the painting. Set by PlaceLight.cs, and black in space.

/// For every color: the direction that there is more of it from (XYZ), and the average (W)
float4 _PlaceRed;
float4 _PlaceGreen;
float4 _PlaceBlue;
/// 1 in a place, and 0 where there is none
half _PlaceShare;
/// How much of the light that they bring themselves is left there. Less in the dark
half _PlaceOwn;

/// On a white surface that is turned to a direction
half3 PlaceLight(float3 direction)
{
    float4 side = float4(direction, 1);
    return max(half3(dot(_PlaceRed, side), dot(_PlaceGreen, side), dot(_PlaceBlue, side)), 0);
}

#endif
