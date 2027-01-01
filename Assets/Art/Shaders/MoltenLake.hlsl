#ifndef SOLAR_MOLTEN_LAKE_INCLUDED
#define SOLAR_MOLTEN_LAKE_INCLUDED

// What the lake of lava, the plates of crust on it and the drops above it share: how the lake moves, and the color of heat.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

/// 0 = a quiet lake, 1 = there is a fountain in it. Set by LavaLakeView
half _LakePower;

/// Where fresh lava comes up, seen from the middle of the lake, in metres. The fountain stands there too
static const float2 Spring = float2(0, -72);
/// How far from there the crust stays open, in metres
static const float SpringReach = 34;

/// The color of something that glows: 0 = cold, .4 = dark red, 1 = orange, 1.6 = yellow
half3 HeatColor(half heat)
{
    return half3(smoothstep(.10h, .75h, heat), smoothstep(.40h, 1.65h, heat) * .80h, smoothstep(1.15h, 2.4h, heat) * .42h);
}

/// Far things in the crater are behind hot, dusty air, which is lit from below
half3 ThroughHotAir(half3 color, float away)
{
    return lerp(color, half3(.50h, .19h, .045h), .42h * (1 - exp(-max(away - 25, 0) / 190)));
}

/// The point between the eyes, so both eyes see the same light
float3 BetweenTheEyes()
{
    #if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    return GetCameraPositionWS();
    #endif
}

#endif
