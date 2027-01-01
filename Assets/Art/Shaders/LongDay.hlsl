#ifndef SOLAR_LONG_DAY_INCLUDED
#define SOLAR_LONG_DAY_INCLUDED

// The sky at the pole of Uranus, where one day and one night take 84 years. It is not a painting but a sum, because the Sun goes all the way
// over. All colors come from LongDayView. The clouds and the skybox both draw this, so there is no edge between them.

#include "Painting.hlsl"

/// Where the Sun is, seen from the point that the clouds were painted from. In W how much of it is above the clouds
float4 _LongDaySun;
half3 _LongDaySunColor;
/// Light from the whole sky, for the clouds
half3 _LongDayAmbient;
half3 _LongDayZenith;
/// In W how bright the stars are
half4 _LongDayHorizon;
/// The air around the Sun, when that is low
half3 _LongDayGlow;
/// Which of the painted lights there are: from ahead (low), from ahead (high), from above
half3 _LongDayAhead;
/// From behind (high), from behind (low)
half2 _LongDayBehind;
/// The only visitor that ever came by: where it is, and in W how bright. 0 when there is nobody
float4 _LongDayVisitor;

static const float ToDegrees = 57.2958;

/// Bright light runs together instead of getting cut off
half3 LikeFilm(half3 color)
{
    return color < .6h ? color : 1 - .4h * exp((.6h - color) * 2.5h);
}

/// Without the Sun and the stars. Far clouds disappear in this
half3 LongDayAir(float3 direction)
{
    half height = direction.y;
    half3 color = lerp(_LongDayZenith, _LongDayHorizon.rgb, exp(-saturate(height) * 5.2h));
    // The arc cosine has too few steps for a small angle
    float away = length(direction - _LongDaySun.xyz) * ToDegrees;
    half toward = saturate(dot(normalize(direction.xz + 1e-5), normalize(_LongDaySun.xz + 1e-4)) * .5h + .5h);
    return color + _LongDayGlow * (exp(-abs(height) * 7.5h) * toward * toward * toward * .75h + exp(-away * .0385) * .55h);
}

/// @param pixel The place on the screen. A bit of noise there, or the player would see steps in such a smooth sky
half3 LongDaySky(float3 direction, float2 pixel)
{
    direction = normalize(direction);
    half3 color = LongDayAir(direction);
    float away = length(direction - _LongDaySun.xyz) * ToDegrees;
    color += half3(1, .99h, .95h) * (_LongDaySun.w * (exp(-away * away * 11.1) * 26 + exp(-away * .667) * 1.5 + exp(-away * .143) * .2));

    // By day there is nothing to look up
    UNITY_BRANCH
    if (_LongDayHorizon.w > 0)
        color += SamplePainting(direction) * (_LongDayHorizon.w * smoothstep(-.05h, .06h, half(direction.y)));

    UNITY_BRANCH
    if (_LongDayVisitor.w > 0)
    {
        float near = length(direction - _LongDayVisitor.xyz) * ToDegrees;
        color += half3(1, .90h, .72h) * (_LongDayVisitor.w * (exp(-near * near * 40) * 4 + exp(-near * 1.7) * .22));
    }

    half noise = half(frac(52.9829189 * frac(dot(floor(pixel), float2(.06711056, .00583715))))) - .5h;
    // The eye sees steps in the dark first, and there one step is a small part of the light
    return color + noise * (.0011h + .008h * color);
}

#endif
