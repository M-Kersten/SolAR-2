#ifndef SOLAR_ROCKET_LIGHT_INCLUDED
#define SOLAR_ROCKET_LIGHT_INCLUDED

// Shared by everything at the launch of Sputnik: the rocket, its flame and the smoke. They are too far away for real lamps.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

/// The middle of the flame in the world, and in W how much light it gives. Set by RocketFireView, and 0 without a flame
float4 _FlamePlace;

/// The point between the eyes. With a flame that turns to each eye apart, the two eyes would see something different
float3 LaunchPlayerPosition()
{
    #if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    return GetCameraPositionWS();
    #endif
}

#endif
