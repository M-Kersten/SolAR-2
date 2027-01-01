#ifndef SOLAR_MODEL_SUN_INCLUDED
#define SOLAR_MODEL_SUN_INCLUDED

// What everything in the solar system in the room needs to know about its sun

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

/// Where the model sun is, set by SolarSystemView in every frame
float4 _ModelSun;

/// One pixel of the headset, at a metre from the eyes, in metres. Thinner things would flicker
static const float PixelSize = .00144;

float3 DirectionToSun(float3 position)
{
    float3 toSun = _ModelSun.xyz - position;
    return toSun * rsqrt(max(dot(toSun, toSun), 1e-6));
}

/// The point between the eyes. Something that shines has to shine at the same place for both of them
float3 BetweenTheEyes()
{
    #if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    return GetCameraPositionWS();
    #endif
}

#endif
