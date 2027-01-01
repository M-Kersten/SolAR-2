#ifndef SOLAR_PHOTO_LIGHT_INCLUDED
#define SOLAR_PHOTO_LIGHT_INCLUDED

// The light that Juno takes a photo with: a thin upright sheet that turns along with it, like the light of a lighthouse.
// PhotoLightView sets these for every shader that can catch it.

/// Where the light comes from. W is how bright it is: 0 when there is none
float4 _PhotoLight;
/// Where it goes. The length is 1, and it is level
float3 _PhotoBeam;

/// How much of the light gets to a place: 1 in the sheet itself, and a faint glow beside it
half PhotoLight(float3 positionWS)
{
    float3 direction = normalize(positionWS - _PhotoLight.xyz);
    // The sine of the angle between the place and the sheet
    float aside = abs(direction.x * _PhotoBeam.z - direction.z * _PhotoBeam.x);
    half ahead = saturate(dot(direction, _PhotoBeam) * 4);
    half sheet = 1 - smoothstep(.012, .050, aside);
    half glow = saturate(1 - aside / .24);
    return max(sheet, glow * glow * .16h) * ahead * _PhotoLight.w;
}

/// The same for a surface that looks in this direction
half PhotoLight(float3 positionWS, float3 normalWS)
{
    float3 toLight = normalize(_PhotoLight.xyz - positionWS);
    return PhotoLight(positionWS) * saturate(dot(normalWS, toLight) * .75h + .25h);
}

#endif
