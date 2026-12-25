#ifndef SOLAR_PROP_LIGHTING_INCLUDED
#define SOLAR_PROP_LIGHTING_INCLUDED

// Light for the wooden, brass and paper props. Space has no lights, so there a few lamps hang around the player. On a
// planet the sun of that planet takes over, with its shadows.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

/// Something that glows close to the props: the sun in the middle of the solar system, set by SolarSystemView, or the
/// lamp of the kiosk, set by KioskView. W is how bright it is, 0 when there is none.
float4 _ModelSun;

/// Sunlight that comes back from a bright planet below the player, set by PaintedPlaceView. Black when there is none.
half4 _PlanetShine;

/// Light that comes and goes: lightning, or the sun at the edge of a shadow. Set by ThunderstormView and MovingShadowView
half4 _PassingLight;

/// From 0 to 1: how much of the lamps around the player is off, so that only things that glow give light. Set by
/// KioskDepartureView
half _LampsOff;

struct PropSurface
{
    half3 albedo;
    float3 normal;
    half occlusion;
    half roughness;
    half metal;
};

struct PropLamps
{
    half3 key;       // the big lamp above the player's left shoulder
    half3 sky;       // soft light from above
    half3 ground;    // soft light from below
    half3 sun;       // glow of the model sun
};

/// The point between the eyes. With the lamps turned to each eye apart, the two eyes would see different highlights
float3 PropPlayerPosition()
{
    #if defined(USING_STEREO_MATRICES)
    return (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * .5;
    #else
    return GetCameraPositionWS();
    #endif
}

/// A soft lamp in the direction of `axis`. A larger `sharpness` makes it smaller.
half PropLobe(float3 ray, float3 axis, half sharpness)
{
    return exp(sharpness * (dot(ray, axis) - 1));
}

/// What a surface mirrors: a warm window behind the player and a cool one beside it
half3 PropSurroundings(float3 ray, half roughness, float3 front, float3 side, PropLamps lamps)
{
    half blur = .08h + roughness;
    half3 light = lerp(lamps.ground, lamps.sky, smoothstep(-blur, blur, ray.y));
    half small = 1 / (.05h + roughness * roughness * 1.4h);
    light += lamps.key * PropLobe(ray, normalize(front * .62 + side * -.55 + float3(0, .62, 0)), small * 1.6h) * lerp(1.7h, .32h, roughness);
    light += lamps.sky * PropLobe(ray, normalize(front * .30 + side * .94 + float3(0, .12, 0)), small * 1.2h) * lerp(1.6h, .30h, roughness);
    return light;
}

half3 PropShade(PropSurface surface, float3 position, PropLamps lamps)
{
    float3 view = GetWorldSpaceNormalizeViewDir(position);
    float3 toPlayer = PropPlayerPosition() - position;
    float3 front = normalize(float3(toPlayer.x, 0, toPlayer.z) + float3(0, 0, 1e-4));
    float3 side = float3(-front.z, 0, front.x);

    Light main = GetMainLight(TransformWorldToShadowCoord(position));
    half outside = dot(main.color, 1) > .001h ? 1 : 0;
    float3 keyDirection = normalize(front * .66 - side * .36 + float3(0, .60, 0));
    float3 direction = lerp(keyDirection, main.direction, outside);
    half3 power = lerp(lamps.key, main.color * lamps.key * main.shadowAttenuation, outside);

    half lampsOn = 1 - _LampsOff;
    lamps.key *= lampsOn;
    lamps.sky *= lampsOn;
    lamps.ground *= lampsOn;
    lamps.ground += _PlanetShine.rgb + _PassingLight.rgb;
    lamps.sky += _PassingLight.rgb;

    // Diffuse
    half facing = saturate(dot(surface.normal, direction));
    half3 around = PropSurroundings(surface.normal, 1, front, side, lamps) * surface.occlusion;
    float3 toSun = _ModelSun.xyz - position;
    float sunDistance = max(dot(toSun, toSun), .04);
    half sunFacing = saturate(dot(surface.normal, toSun * rsqrt(sunDistance)) * .75h + .25h);
    half3 sunlight = lamps.sun * _ModelSun.w * (sunFacing / sunDistance) * surface.occlusion;
    half3 color = surface.albedo * (1 - surface.metal) * (power * facing + around + sunlight);

    // Mirrored
    half3 mirror = lerp(.04h, surface.albedo, surface.metal);
    half grazing = 1 - saturate(dot(surface.normal, view));
    half fresnel = grazing * grazing;
    fresnel *= fresnel * grazing;
    half3 reflected = mirror + (max(1 - surface.roughness, mirror) - mirror) * fresnel;
    color += PropSurroundings(reflect(-view, surface.normal), surface.roughness, front, side, lamps) * reflected * surface.occlusion;

    float3 halfway = normalize(direction + view);
    half alpha = max(surface.roughness * surface.roughness, .03h);
    half nh = saturate(dot(surface.normal, halfway));
    half lh = saturate(dot(direction, halfway));
    half d = nh * nh * (alpha * alpha - 1) + 1.0001h;
    half shine = min(alpha * alpha / (d * d * max(.1h, lh * lh) * (alpha * 4 + 2)), 12);
    return color + mirror * shine * power * facing;
}

float PropHash(float2 cell)
{
    float3 p = frac(float3(cell.xyx) * .1031);
    p += dot(p, p.yzx + 33.33);
    return frac((p.x + p.y) * p.z);
}

float PropNoise(float2 position)
{
    float2 cell = floor(position), f = frac(position);
    f = f * f * (3 - 2 * f);
    return lerp(lerp(PropHash(cell), PropHash(cell + float2(1, 0)), f.x), lerp(PropHash(cell + float2(0, 1)), PropHash(cell + float2(1, 1)), f.x), f.y);
}

/// Ink and paint are never even: how much of it is left at a place, given in millimetres
half PropInk(float2 millimetres, half wear)
{
    half noise = .55h * PropNoise(millimetres * 1.9) + .45h * PropNoise(millimetres * .45);
    return saturate((noise - wear) / .10h + .5h);
}

#endif
