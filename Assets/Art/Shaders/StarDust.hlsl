#ifndef SOLAR_STAR_DUST_INCLUDED
#define SOLAR_STAR_DUST_INCLUDED

// What the dust and the gas around the young sun have in common: where the planets are, and how far they have swept their
// orbits clean. All of this is set by StarDustView. Everything is seen from the sun, in metres.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

static const float Round = 6.2831853;

static const half3 DarkDust = half3(.22, .32, .72);
static const half3 NearDust = half3(1, .80, .46);
static const half3 MiddleDust = half3(1, .40, .20);
static const half3 FarDust = half3(.42, .36, 1);
/// A planet that is still hot, and everything that falls on it
static const half3 Fire = half3(1, .50, .18);
/// The light of the sun when it starts to shine
static const half3 FirstLight = half3(1, .82, .55);

/// Where it is, and how far it has swept its orbit, from 0 to 1
float4 _Planets[8];
/// The size of the orbit, where the planet was born between the dust, the part of its way that is one round, and how far the
/// dust has turned
float4 _Rings[8];
/// How much the orbit goes up along X and Z, how hot the planet is, and the length of its tail in radians
float4 _Tilts[8];
/// How far it has fallen together, how much of it can be seen, how far it has been cleaned up into rings, and how far the
/// rest is blown away. All from 0 to 1
float4 _Dust;
/// Of the light that goes through the dust, how far it is from the sun, and how bright. Then the same for the flash of the
/// sun: its size, and how bright it is
float4 _Shine;
/// How far the dust at a metre from the sun has turned
float _Turned;

float3 OnOrbit(float angle, float radius, float height)
{
    float sine, cosine;
    sincos(angle, sine, cosine);
    return float3(sine * radius, height, cosine * radius);
}

half3 DustColor(float radius)
{
    half3 color = lerp(NearDust, MiddleDust, smoothstep(.5, 1.6, radius));
    return lerp(color, FarDust, smoothstep(1.6, 3.3, radius));
}

/// Two arms that go around in the disk
half Arms(float angle, float radius)
{
    return .5 + .5 * cos(2 * (angle - _Turned * .4) - 5 * log(max(radius, .1)));
}

/// How much the light of the sun has just reached this place
half Crest(float radius)
{
    half crest = (radius - _Shine.x) / .32;
    return _Shine.y * exp(-crest * crest);
}

/// The planet comes past, and takes everything here along
/// @param start Where this was when the planet was born, around the sun
/// @returns How far that has happened, from 0 to 1
float SweptBy(int planet, float start)
{
    float swept = _Planets[planet].w;
    float ahead = frac((_Rings[planet].y - start) / Round) * _Rings[planet].z;
    return swept > 0 ? saturate((swept - ahead * .9) / .1) : 0;
}

/// Nothing flies into the eyes of the player
half NotTooClose(float3 position, float from, float to)
{
    return smoothstep(from, to, distance(GetCameraPositionWS(), position));
}

#endif
