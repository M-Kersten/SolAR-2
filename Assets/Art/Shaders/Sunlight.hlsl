#ifndef SOLAR_SUNLIGHT_INCLUDED
#define SOLAR_SUNLIGHT_INCLUDED

// The sun of a planet, with soft shadows. URP has soft shadows too, but with other keywords on a headset than in the editor. A shader that
// only knows one of them gets hard shadows on the other. This one is the same everywhere, and it looks at the shadow map four times, not nine.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

/// How far the four looks are from the middle, in squares of the shadow map
static const float ShadowSpread = .8;

/// Where a place is in the shadow map, and in W how much of the shadow is gone because it is far away. In the vertex shader this is a lot
/// cheaper than for every pixel. It is the same: the map lies flat, so in between two corners everything is halfway. With more than one map
/// a pixel has to find its own, and then this is only the place in the world
float4 ShadowPlace(float3 positionWS)
{
    #if defined(MAIN_LIGHT_CALCULATE_SHADOWS) && !defined(_MAIN_LIGHT_SHADOWS_CASCADE)
    return float4(TransformWorldToShadowCoord(positionWS).xyz, GetMainLightShadowFade(positionWS));
    #else
    return float4(positionWS, 0);
    #endif
}

/// How much of the sun gets to a place: 0 in the middle of a shadow, 1 outside it
/// @param shadowPlace From ShadowPlace, or from ShadowPlaceOn
half SunInPlace(float4 shadowPlace)
{
    half lit = 1;
    #if defined(MAIN_LIGHT_CALCULATE_SHADOWS)
    #if defined(_MAIN_LIGHT_SHADOWS_CASCADE)
    shadowPlace = float4(TransformWorldToShadowCoord(shadowPlace.xyz).xyz, GetMainLightShadowFade(shadowPlace.xyz));
    #endif
    float3 place = shadowPlace.xyz;
    // Most of what a player sees is further away than the shadow map reaches, and then there is nothing to look up
    UNITY_BRANCH
    if (all(saturate(place) == place))
    {
        // Turned a bit, or the four looks would show the squares of the map
        float2 reach = _MainLightShadowmapSize.xy * ShadowSpread;
        float2 one = reach * float2(.92, .38), other = reach * float2(-.38, .92);
        half4 looks;
        looks.x = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(place.xy + one, place.z));
        looks.y = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(place.xy - one, place.z));
        looks.z = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(place.xy + other, place.z));
        looks.w = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(place.xy - other, place.z));
        lit = lerp(1, dot(looks, .25h), half(_MainLightShadowParams.x));
        lit = lerp(lit, 1, half(saturate(shadowPlace.w)));
    }
    #endif
    return lit;
}

/// The same for one pixel
half SunAt(float3 positionWS)
{
    return SunInPlace(ShadowPlace(positionWS));
}

/// Where something that throws a shadow itself is in the shadow map. The place is moved off its own surface, as far as the four looks
/// reach, or it would get stripes of its own shadow. URP can move what throws the shadow instead, but then a thin pipe gets the shadow of
/// a tree
float4 ShadowPlaceOn(float3 positionWS, float3 normalWS)
{
    #if defined(MAIN_LIGHT_CALCULATE_SHADOWS)
    // How wide a square of the shadow map is, in metres
    float square = _MainLightShadowmapSize.x / max(length(_MainLightWorldToShadow[0][0].xyz), 1e-3);
    float facing = dot(normalWS, _MainLightPosition.xyz);
    positionWS += normalWS * (square * 1.8 * sqrt(saturate(1 - facing * facing)));
    #endif
    return ShadowPlace(positionWS);
}

/// @param shadowPlace From ShadowPlaceOn, made in the vertex shader
Light SunOn(float4 shadowPlace)
{
    Light sun = GetMainLight();
    sun.shadowAttenuation = SunInPlace(shadowPlace);
    return sun;
}

/// The same for one pixel
Light SunOn(float3 positionWS, float3 normalWS)
{
    return SunOn(ShadowPlaceOn(positionWS, normalWS));
}

#endif
