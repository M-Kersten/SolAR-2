#ifndef SOLAR_AIR_INCLUDED
#define SOLAR_AIR_INCLUDED

// The air of a place that has real land: what is far away gets the color of the air, and most of it lies as a thin haze on the ground.
// The view of the place sets it, everything else here is 0, and then there is no air in between. Fog of Unity can't do this: it knows no
// height, and it is not in the build because no scene has it.

/// How much air, for every metre: everywhere (X), and extra at the ground (Y). Z: how high that lies, W: the height of the ground, in metres
float4 _Air;
/// The color of the air: away from the sun, and towards it
half4 _AirColor;
half4 _AirToSun;

/// @param way From above, and not zero
half3 AirColor(float2 way)
{
    half toSun = exp(7 * (dot(normalize(way), normalize(_MainLightPosition.xz + float2(0, 1e-4))) - 1));
    return lerp(_AirColor.rgb, _AirToSun.rgb, toSun);
}

/// RGB: the light of the air itself. A: what is left of the light from behind it. For the vertex shader
half4 AirBetween(float3 positionWS)
{
    if (_Air.x <= 0)
        return half4(0, 0, 0, 1);

    float3 eyes = GetCameraPositionWS();
    float3 way = positionWS - eyes;
    // The haze gets thinner with the height. This is its mean along the way
    float here = exp(-max(eyes.y - _Air.w, 0) / _Air.z), there = exp(-max(positionWS.y - _Air.w, 0) / _Air.z);
    float mean = abs(way.y) < .05 ? here : clamp(_Air.z * (here - there) / way.y, min(here, there), max(here, there));
    half left = exp(-length(way) * (_Air.x + _Air.y * mean));
    return half4(AirColor(way.xz + 1e-4) * (1 - left), left);
}

#endif
