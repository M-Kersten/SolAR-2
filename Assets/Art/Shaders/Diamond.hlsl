#ifndef SOLAR_DIAMOND_INCLUDED
#define SOLAR_DIAMOND_INCLUDED

// What light does in a diamond, and what there is around it: a painting of 360 degrees, and the four lanterns on the deck

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

TEXTURE2D(_Painting);
SAMPLER(sampler_Painting);

/// No other clear thing bends light so much
static const float DiamondIndex = 2.42;

/// The color of the lanterns
static const half3 LanternColor = half3(1, .72, .40);
/// The flames, from the eyes of the player in the middle of the deck. The same as in DeckLightView
static const float3 LanternPlaces[4] = { float3(1.0536, -.548, 1.0536), float3(-1.0536, -.548, 1.0536), float3(1.0536, -.548, -1.0536), float3(-1.0536, -.548, -1.0536) };

/// `way` is seen from the painting. Without the exact place for behind the player: these are only glimpses
half3 PaintingAt(float3 way, half blur)
{
    float2 place = float2(atan2(way.x, way.z) * INV_TWO_PI + .5, asin(clamp(way.y, -1, 1)) * INV_PI + .5);
    return SAMPLE_TEXTURE2D_LOD(_Painting, sampler_Painting, place, blur).rgb;
}

/// Small white lights all around that nobody sees. Only a diamond shows them, so that it always sparkles when it turns
static const float3 SparkPlaces[8] = { float3(.36, .80, .48), float3(-.66, .52, .54), float3(.84, .16, -.52), float3(-.42, .30, -.86), float3(.12, -.35, .93), float3(-.92, -.28, .26), float3(.57, -.70, .43), float3(-.14, .95, -.28) };

half Sparks(float3 way, half sharpness)
{
    half sum = 0;
    for (int i = 0; i < 8; i++)
        sum += pow(saturate(dot(way, SparkPlaces[i])), sharpness);
    return sum;
}

/// How much a surface mirrors, for how straight you look at it (0 to 1)
half DiamondMirror(half straight)
{
    half side = 1 - straight;
    half square = side * side;
    return .172h + .828h * square * square * side;
}

/// The point between the eyes, so that a small diamond flashes for both of them at the same moment
float3 PlayerEyes()
{
    #if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    return GetCameraPositionWS();
    #endif
}

#endif
