#ifndef SOLAR_SUNRISE_INCLUDED
#define SOLAR_SUNRISE_INCLUDED

// A place where the Sun comes up over a painting, on a world without air. The painting has the Sun as high as it gets there. A second
// picture says for every spot when the first light comes. There is no dawn: without air it is dark until the Sun itself is there.
// Made by build_places.py of Mercury.

/// Red: how high the Sun is when it starts to shine there, or 1 where there is sky. Green: how much of its light is there at once, on
/// a side that looks at the Sun. Blue: how light it is at night, as a square root. Eyes see no colours then, so that is all of it
TEXTURE2D(_Morning);
SAMPLER(sampler_Morning);

/// Where the middle of the Sun is, seen from the point that the painting was made from (XYZ), and how high that is in degrees (W). Set
/// by DoubleSunriseView
float4 _RisingSun;
/// Its radius in degrees, how much of it the player sees (0 to 1), and how used their eyes are to the dark (1 = completely)
half4 _RisingSunLook;

/// In degrees. Red goes from the lowest height, over so many
static const float FirstLight = -2;
static const float LightRange = 12;
/// How high the Sun is in the painting
static const half PaintedHeight = 8;
static const half3 NightTint = half3(.66h, .80h, 1);

half4 SampleMorning(float2 place)
{
    return SAMPLE_TEXTURE2D(_Morning, sampler_Morning, place);
}

/// The part of the light in the painting that is there already, from 0 to 1
half SunriseReach(half4 morning)
{
    half radius = _RisingSunLook.x;
    // Between the middle of the Sun and what hides it from this spot
    half above = half(_RisingSun.w - (morning.r * LightRange + FirstLight));
    half high = saturate(half(_RisingSun.w) / PaintedHeight);
    // The first light only touches flat ground, but a rock that looks at the Sun gets all of it
    half strength = lerp(sqrt(high) * (.35h + .65h * high), 1, morning.g);
    half reach = smoothstep(-radius, radius, above) * strength;
    // In the end everything is as it was painted
    return lerp(reach, 1, smoothstep(.78h, 1, high));
}

half3 SunriseNight(half4 morning)
{
    return NightTint * (morning.b * morning.b * _RisingSunLook.z);
}

/// What the Sun is before it is up, and after that. Only for a pixel of the sky
/// @param pixel The place on the screen. A bit of noise there, or the player would see steps in such a dark sky
half3 SunInSunrise(float3 direction, float2 pixel)
{
    direction = normalize(direction);
    float3 way = direction - _RisingSun.xyz;
    // The distance between two directions is nearly the angle, as long as they are close to each other
    float away = length(way) * 57.2958;
    float radius = _RisingSunLook.x;
    half seen = _RisingSunLook.y;

    // The same as in the paintings with a Sun: its light, and the glow that such a bright light gives in the eyes
    half3 light = half3(1, .965h, .90h) * half(4 * smoothstep(radius + .03, radius - .06, away)
        + (.94 * exp(-away / 1.3) + .06 * exp(-away / 7)) * seen);

    // Before that the player sees what the Sun always hides: thin hot gas with long rays, and then a cone of light. That is
    // dust between the planets, far away in their plane
    half hidden = 1 - seen;
    UNITY_BRANCH
    if (hidden > .01h)
    {
        float solar = max(away / radius, 1) - 1;
        float around = atan2(way.y, dot(way.xz, float2(_RisingSun.z, -_RisingSun.x)) + 1e-5);
        half rays = half(.62 + .22 * sin(around * 5 + 1.3) + .16 * sin(around * 9 - .6));
        half corona = half(.55 * exp(-solar * 1.5)) + rays * half(.26 * exp(-solar * .42));
        float aside = (direction.x * _RisingSun.z - direction.z * _RisingSun.x) * 57.2958;
        float up = max(direction.y, 0) * 57.2958;
        half dust = half(.034 * exp(-up / 15) * exp(-aside * aside / (14 + 110 * exp(-up / 9))));
        light += (half3(.92h, .96h, 1) * corona + half3(1, .90h, .76h) * dust) * (hidden * hidden);
    }

    half noise = half(frac(52.9829189 * frac(dot(floor(pixel), float2(.06711056, .00583715))))) - .5h;
    return max(0, light + noise * .0012h);
}

/// For the sky and its rim: the land that is far away, and the sky above it
half3 PaintSunrise(half3 painted, float2 place, float3 direction, float2 pixel)
{
    half4 morning = SampleMorning(place);
    half3 color = painted * SunriseReach(morning) + SunriseNight(morning);
    half isSky = smoothstep(.965h, .99h, morning.r);
    UNITY_BRANCH
    if (isSky > 0)
        color = lerp(color, SunInSunrise(direction, pixel), isSky);
    return color;
}

#endif
