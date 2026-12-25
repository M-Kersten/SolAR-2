#ifndef SOLAR_PAINTING_INCLUDED
#define SOLAR_PAINTING_INCLUDED

// A painting of 360 degrees around the eyes of the player. Straight ahead (+Z) is in the middle of the picture.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

TEXTURE2D(_Painting);
SAMPLER(sampler_Painting);

TEXTURE2D(_Wind);
SAMPLER(sampler_Wind);
/// How far the fastest clouds move in one round, in parts of the picture, and how many seconds a round takes
float _WindReach;
float _WindRound;

/// Four strikes of lightning, one in each channel: the light that they throw on the clouds. A strike in the picture is never
/// brighter than 1, so the color makes it as bright as it should be
TEXTURE2D(_Strikes);
SAMPLER(sampler_Strikes);
half3 _StrikeColor;
/// How bright each of them is at this moment. Set by ThunderstormView
half4 _StrikeLight;

/// Where a direction is in the painting, seen from the point that it was painted from
float2 PlaceInPainting(float3 direction)
{
    direction = normalize(direction);
    float around = atan2(direction.x, direction.z) * INV_TWO_PI;
    float height = asin(clamp(direction.y, -1, 1)) * INV_PI + .5;

    // Behind the player `around` jumps from .5 to -.5. The graphics chip then takes the smallest version of the picture,
    // which shows as a thin line. The same place counted from 0 to 1 jumps in front of the player, so use the one without jump.
    float aroundFromBehind = frac(around);
    around = fwidth(around) <= fwidth(aroundFromBehind) + 1e-5 ? around : aroundFromBehind;
    return float2(around + .5, height);
}

/// What the sun adds to a painting in the dark: its color as a square root, and in alpha when it gets there. 1 is first
TEXTURE2D(_Sunlight);
SAMPLER(sampler_Sunlight);
/// How far the sunlight has come: 0 is nowhere, more than 1.2 is everywhere. Set by MovingShadowView
half _SunlightReach;

half3 SamplePainting(float3 direction)
{
    return SAMPLE_TEXTURE2D(_Painting, sampler_Painting, PlaceInPainting(direction)).rgb;
}

half3 SampleStrikes(float2 place)
{
    half3 light = 0;
    // Most of the time it is dark, and then there is nothing to look up
    UNITY_BRANCH
    if (dot(_StrikeLight, 1) > 0)
    {
        // The picture has the square root, which leaves more steps for faint light
        half4 strikes = SAMPLE_TEXTURE2D(_Strikes, sampler_Strikes, place);
        light = dot(strikes * strikes, _StrikeLight) * _StrikeColor;
    }

    return light;
}

half3 SampleSunlight(float2 place)
{
    half3 light = 0;
    // Most of the time the sun is hidden, and then there is nothing to look up
    UNITY_BRANCH
    if (_SunlightReach > 0)
    {
        half4 sunlight = SAMPLE_TEXTURE2D(_Sunlight, sampler_Sunlight, place);
        // A shadow of something that is far away has a soft edge
        half edge = 1 - _SunlightReach;
        light = sunlight.rgb * sunlight.rgb * smoothstep(edge, edge + .2h, sunlight.a);
    }

    return light;
}

/// The same as SamplePainting, but the clouds in it stream. Two copies of the painting move with the wind. Before one of them is pulled too
/// far out of shape, the other takes over, and it starts again unseen.
half3 SampleStreamingPainting(float3 direction)
{
    float2 place = PlaceInPainting(direction);
    // Red is to the right and green is up. 128 is no wind: exactly half does not exist in 8 bits
    float2 wind = (SAMPLE_TEXTURE2D(_Wind, sampler_Wind, place).rg * 255 - 128) / 127 * _WindReach;
    float first = frac(_Time.y / _WindRound);
    float second = frac(first + .5);
    half3 firstCopy = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place - wind * (first - .5)).rgb;
    half3 secondCopy = SAMPLE_TEXTURE2D(_Painting, sampler_Painting, place - wind * (second - .5)).rgb;
    return lerp(firstCopy, secondCopy, abs(2 * first - 1));
}

#endif
