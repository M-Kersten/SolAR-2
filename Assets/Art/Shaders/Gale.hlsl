#ifndef SOLAR_GALE_INCLUDED
#define SOLAR_GALE_INCLUDED

// Shared by everything in Gale crater on Mars. Its land is painted with light and shadows, so it needs no lamp. At the end
// of the trip evening falls, and on Mars that is blue.

#include "Painting.hlsl"

/// 0 is the light when the player lands, 1 is the blue evening. Set by CraterView
half _Evening;

/// Red: clouds of dust. Green: grains of sand. Blue: bubbles. It fits on itself on all sides
TEXTURE2D(_Noise);
SAMPLER(sampler_Noise);

half3 Dusk(half3 color)
{
    return color * lerp(1, half3(.34, .47, .66), _Evening);
}

/// The color of the air close to the horizon
half3 GaleAir()
{
    return lerp(half3(.457, .282, .199), half3(.238, .206, .219), _Evening);
}

/// How much air there is in between: at a kilometre about a tenth
half AirTo(float3 position)
{
    return 1 - exp(-distance(position, GetCameraPositionWS()) / 9000);
}

/// Bright parts bend softly to white, just like in the painted pictures
half3 SoftWhite(half3 color)
{
    return lerp(color, .6h + .4h * (1 - exp(-(color - .6h) / .4h)), step(.6h, color));
}

TEXTURE2D(_Day);
SAMPLER(sampler_Day);
TEXTURE2D(_Night);

/// The sky by day and in the evening, only as sharp as `blur` asks. Most of the time it is one of them
half3 GaleSky(float3 direction, float blur)
{
    float2 place = PlaceInPainting(direction);
    half3 color = 0;
    UNITY_BRANCH
    if (_Evening < 1)
        color = SAMPLE_TEXTURE2D_LOD(_Day, sampler_Day, place, blur).rgb * (1 - _Evening);
    UNITY_BRANCH
    if (_Evening > 0)
        color += SAMPLE_TEXTURE2D_LOD(_Night, sampler_Day, place, blur).rgb * _Evening;
    return color;
}

#endif
