#ifndef SOLAR_GALE_INCLUDED
#define SOLAR_GALE_INCLUDED

// Shared by everything in Gale crater on Mars. Its land is painted with light and shadows, so it needs no lamp. At the end
// of the trip evening falls, and on Mars that is blue.

#include "Painting.hlsl"
#include "Air.hlsl"

/// 0 is the light when the player lands, 1 is the blue evening. Set by CraterView
half _Evening;

/// Red: clouds of dust. Green: grains of sand. Blue: bubbles. It fits on itself on all sides
TEXTURE2D(_Noise);
SAMPLER(sampler_Noise);

half3 Dusk(half3 color)
{
    return color * lerp(1, half3(.34, .47, .66), _Evening);
}

/// Where the wind goes, just like the ripples in the painted sand. X and Z
static const float2 WindWay = float2(.552, .834);

/// High in the air drift thin clouds of dust. Under them the light is a bit less, and that place moves slowly over the land. For the vertex shader
half HighDust(float3 positionWS)
{
    // Two sizes, or it looks like a pattern
    float2 place = positionWS.xz - WindWay * (_Time.y * 1.5);
    half dust = SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, place / 170, 2).r * .65h + SAMPLE_TEXTURE2D_LOD(_Noise, sampler_Noise, place.yx / 67 + .3, 2).r * .35h;
    return 1 + .30h * smoothstep(.34, .64, dust) - .19h;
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
