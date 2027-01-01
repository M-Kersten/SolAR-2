#ifndef SOLAR_PAINTED_SKY_INCLUDED
#define SOLAR_PAINTED_SKY_INCLUDED

// The colors of a painted sky: for the skybox, and for the rim of sky around everything that stands in front of it. Both have to be exactly
// the same, or the player sees where the one ends.

#include "Painting.hlsl"
#if defined(_SUNRISE)
#include "Sunrise.hlsl"
#endif

#if defined(_FIRE)
/// Where the fire of a rocket is, seen from the point that the sky was painted from, and in W how much light it gives. Set by
/// RocketFireView, and 0 without a fire
float4 _FireInSky;
half3 _FireAirColor;

/// A fire that large lights the dust and the clouds all around it. It has no edge anywhere: a round spot of light in front of the sky does,
/// and then you see that the sky is only a picture
/// @param pixel The place on the screen. A bit of noise there, or the player would see steps in it
half3 LightByFire(half3 painted, float3 direction, float2 pixel)
{
    UNITY_BRANCH
    if (_FireInSky.w > 0)
    {
        direction = normalize(direction);
        half facing = half(dot(direction, _FireInSky.xyz)) - 1;
        half wide = exp(facing * 2.6h);
        half close = exp(facing * 26);
        half mist = exp(-abs(half(direction.y)) * 7);
        // The clouds are the lightest part of the painted sky, and they catch most of it
        half clouds = saturate(dot(painted, half3(.3h, .5h, .2h)) * 9 - .1h);
        half light = wide * (.16h + .62h * clouds + .5h * mist) + close * .75h;
        // Eyes get used to so much light, and then the night looks darker
        painted *= 1 - .35h * saturate(_FireInSky.w);
        half noise = half(frac(52.9829189 * frac(dot(floor(pixel), float2(.06711056, .00583715))))) - .5h;
        painted += _FireAirColor * (light * _FireInSky.w) + noise * .004h;
    }

    return painted;
}
#endif

/// @param pixel The place on the screen
half3 SamplePaintedSky(float3 fromPainter, float2 pixel)
{
    #if defined(_WIND)
    half3 color = SampleStreamingPainting(fromPainter);
    #else
    half3 color = SamplePainting(fromPainter);
    #endif

    #if defined(_LIGHTNING)
    color += SampleStrikes(PlaceInPainting(fromPainter));
    #elif defined(_SUNLIGHT)
    color += SampleSunlight(PlaceInPainting(fromPainter));
    #elif defined(_NIGHT)
    color = PaintNight(color, PlaceInPainting(fromPainter), pixel);
    #elif defined(_SUNRISE)
    color = PaintSunrise(color, PlaceInPainting(fromPainter), fromPainter, pixel);
    #endif

    #if defined(_FIRE)
    color = LightByFire(color, fromPainter, pixel);
    #endif
    return color;
}

#endif
