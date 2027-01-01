#ifndef SOLAR_PAINTING_INCLUDED
#define SOLAR_PAINTING_INCLUDED

// A painting of 360 degrees around the eyes of the player. Straight ahead (+Z) is in the middle of the picture.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "MirrorLight.hlsl"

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
    // The chip looks at blocks of four pixels. All four have to use the same one, or that block shows the average of the whole picture
    float jumps = fwidth(around) > fwidth(aroundFromBehind) + 1e-5 ? 1 : 0;
    jumps += fwidth(jumps);
    return float2((jumps > 0 ? aroundFromBehind : around) + .5, height);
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

/// A part of the painting that is dark, painted once more with light on it. In alpha: where ice glitters
TEXTURE2D(_Lit);
SAMPLER(sampler_Lit);
/// Where that part is in the painting: its lower left corner, and its size
float4 _LitPart;

float LitHash(float2 cell)
{
    float3 p = frac(float3(cell.xyx) * .1031);
    p += dot(p, p.yzx + 33.33);
    return frac((p.x + p.y) * p.z);
}

/// What the light of the mirror adds to a painting. Where that is already lit, it only gets a bit brighter
half3 SampleMirrorLight(float2 place, float3 positionWS, half3 painted)
{
    half3 light = 0;
    // Most of the time there is no mirror, and then there is nothing to look up
    UNITY_BRANCH
    if (_MirrorPlace.w > 0)
    {
        float2 part = (place - _LitPart.xy) / _LitPart.zw;
        half4 lit = SAMPLE_TEXTURE2D(_Lit, sampler_Lit, part);
        float2 edge = 1 - smoothstep(.45, .5, abs(part - .5));
        // The ground right in front of the player is already lit
        half inside = edge.x * edge.y * smoothstep(.045, .135, part.y);
        half amount = MirrorLight(positionWS);
        light = lerp(painted * .8h, lit.rgb, inside) * amount;

        // Every crystal shines when the light comes from its own side. The light is never quite still, so they take turns
        float2 cell = floor(part * float2(760, 380));
        float turn = LitHash(cell) + dot(_MirrorBeam, float3(11, 17, 7)) + _Time.y * .11;
        half shine = pow(abs(sin(turn * TWO_PI)), 40) * step(.86, LitHash(cell + 71));
        light += shine * lit.a * amount * 1.6h;
    }

    return light;
}

/// How far the tip of a plant goes (metres), and in W how often in a second
float4 _Sway;
/// From one gust to the next, in metres
float _SwayWave;

/// A gust that comes over the land: how far it pushes the tip of a plant (metres). Set by GustView, and 0 everywhere else
float4 _LandGust;

/// Where the wind or the water takes a plant. Gusts come over the land one after the other, and no two plants do the same
float3 SwayAt(float3 place, half tip)
{
    float2 heading = normalize(_Sway.xz + float2(1e-4, 0));
    float wave = (_Time.y * _Sway.w - dot(place.xz, heading) / _SwayWave) * TWO_PI;
    float gust = .6 + .4 * sin(wave * .31 + dot(place.xz, float2(.9, 1.7)));
    float bend = gust * (.45 + .55 * sin(wave)) + .16 * sin(wave * 3.3 + dot(place.xz, float2(7.1, 5.3)));
    // A tip goes around its root, so it also comes down a bit
    float3 way = _Sway.xyz * bend + _LandGust.xyz * (.75 + .25 * sin(_Time.y * 13 + dot(place.xz, float2(3.1, 2.3))));
    return (way - float3(0, dot(way.xz, way.xz), 0)) * tip;
}

/// How far the night has come over a painting of the evening: 0 is the evening as it was painted, 1 is the middle of the night.
/// Set by NightfallView, and 0 everywhere else
half _Nightfall;
/// How much light comes from everybody in the sky, from 0 to 1. Set by NightfallView
half _Starlight;

/// The land at night is darker and more blue. Only a lit window stays as warm as it was
half3 LandAtNight(half3 painted)
{
    half light = dot(painted, half3(.2126h, .7152h, .0722h));
    half warm = saturate((painted.r - 1.6h * painted.b) * 6) * saturate((light - .12h) * 6);
    half3 dark = (light * half3(.186h, .26h, .384h) + painted * .1h) * (1 + .8h * _Starlight);
    return lerp(painted, lerp(dark, painted, warm), _Nightfall);
}

/// For everything close by: most of the time it is not night, and then this costs nothing
half3 AtNight(half3 painted)
{
    UNITY_BRANCH
    if (_Nightfall > 0)
        painted = LandAtNight(painted);
    return painted;
}

/// The sky at night. In alpha: where the painting has sky, and not a mountain
TEXTURE2D(_NightSky);
SAMPLER(sampler_NightSky);

/// @param pixel The place on the screen. A bit of noise there, or the player would see steps in such a dark sky
half3 PaintNight(half3 evening, float2 place, float2 pixel)
{
    half4 night = SAMPLE_TEXTURE2D(_NightSky, sampler_NightSky, place);
    // The dark comes from above. The last light is low in the sky
    half low = 1 - saturate((place.y - .5) * 3.4);
    half dark = smoothstep(0, 1, saturate(_Nightfall * 1.8h - low * .8h));
    half noise = frac(52.9829189 * frac(dot(floor(pixel), float2(.06711056, .00583715)))) - .5;
    return lerp(LandAtNight(evening), lerp(evening, night.rgb, dark), night.a) + noise * .0012h * dark;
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
