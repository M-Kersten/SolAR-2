#ifndef SOLAR_PROP_LIGHTING_INCLUDED
#define SOLAR_PROP_LIGHTING_INCLUDED

// Light for the wooden, brass and paper props. Space has no lights, so there a few lamps hang around the player. On a
// planet the sun of that planet takes over, with its shadows.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Sunlight.hlsl"
#include "PhotoLight.hlsl"
#include "PlaceLight.hlsl"

/// Something that glows close to the props: the sun in the middle of the solar system, set by SolarSystemView, or the
/// lamp of the kiosk, set by KioskView. W is how bright it is, 0 when there is none.
float4 _ModelSun;

/// Sunlight that comes back from a bright planet below the player, set by PaintedPlaceView. Black when there is none.
half4 _PlanetShine;

/// Light that comes and goes: lightning, or the sun at the edge of a shadow. Set by ThunderstormView and MovingShadowView
half4 _PassingLight;
/// From 0 to 1: how much of that light comes from below, like the light of a lake of lava. Set by LavaLakeView
half _PassingFromBelow;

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

/// The same for a lamp that hangs around the player. Where the lamps hang: their part to the front, to the side and up. These have a length
/// of 1, and front and side lie flat, so nothing has to be made that long for every pixel
static const half3 KeyLamp = half3(.6862h, -.3743h, .6238h);
static const half3 WarmWindow = half3(.5990h, -.5314h, .5990h);
static const half3 CoolWindow = half3(.3018h, .9457h, .1207h);

/// What a surface mirrors: a warm window behind the player and a cool one beside it
half3 PropSurroundings(half3 ray, half roughness, half3 front, half3 side, PropLamps lamps)
{
    half blur = .08h + roughness;
    half3 light = lerp(lamps.ground, lamps.sky, smoothstep(-blur, blur, ray.y));
    half small = 1 / (.05h + roughness * roughness * 1.4h);
    half3 around = half3(dot(ray.xz, front.xz), dot(ray.xz, side.xz), ray.y);
    half2 lobes = exp(small * half2(1.6h, 1.2h) * (half2(dot(around, WarmWindow), dot(around, CoolWindow)) - 1));
    lobes *= lerp(half2(1.7h, 1.6h), half2(.32h, .30h), roughness);
    light += lamps.key * lobes.x + lamps.sky * lobes.y;
    return light;
}

/// The light of the model sun at a place, where 1 is as bright as at a metre from the normal sun. Close to it things would
/// only be white, so there it is never more than this
half ModelSunlight(float3 toSun)
{
    return min(_ModelSun.w / max(dot(toSun, toSun), .0001), 2.5h);
}

/// In the sunlight of a place the lamps are only there to help. Their colors belong to another place, and the sky and the ground
/// of this one give light too. `there` is 1 in a place with a sun
PropLamps PropLampsInPlace(PropLamps lamps, half there)
{
    const half3 luminance = half3(.2126h, .7152h, .0722h);
    lamps.key = lerp(lamps.key, dot(lamps.key, luminance), there);
    lamps.sky = lerp(lamps.sky, dot(lamps.sky, luminance) * _PlaceOwn + PlaceLight(float3(0, 1, 0)), there);
    lamps.ground = lerp(lamps.ground, dot(lamps.ground, luminance) * _PlaceOwn + PlaceLight(float3(0, -1, 0)), there);
    return lamps;
}

/// How much less wood and paint mirror at their edge in a place
static const half EdgeInPlace = .75h;

/// @param main The sun of this place, with its shadow
half3 PropShade(PropSurface surface, float3 position, PropLamps lamps, Light main)
{
    half3 view = half3(GetWorldSpaceNormalizeViewDir(position));
    float3 toPlayer = PropPlayerPosition() - position;
    half3 front = half3(normalize(float3(toPlayer.x, 0, toPlayer.z) + float3(0, 0, 1e-4)));
    half3 side = half3(-front.z, 0, front.x);

    half outside = dot(main.color, 1) > .001h ? 1 : 0;
    lamps = PropLampsInPlace(lamps, _PlaceShare * outside);
    half3 keyDirection = front * KeyLamp.x + side * KeyLamp.y + half3(0, KeyLamp.z, 0);
    float3 direction = lerp(keyDirection, main.direction, outside);
    half3 power = lerp(lamps.key, main.color * lamps.key * main.shadowAttenuation, outside);

    half lampsOn = 1 - _LampsOff;
    lamps.key *= lampsOn;
    lamps.sky *= lampsOn;
    lamps.ground *= lampsOn;
    lamps.ground += _PlanetShine.rgb + _PassingLight.rgb;
    lamps.sky += _PassingLight.rgb * (1 - .8h * _PassingFromBelow);

    // Diffuse
    half facing = saturate(dot(surface.normal, direction));
    half3 around = PropSurroundings(surface.normal, 1, front, side, lamps) * surface.occlusion;
    half3 color = surface.albedo * (1 - surface.metal) * (power * facing + around);
    UNITY_BRANCH
    if (_PhotoLight.w > 0)
        color += surface.albedo * half3(1, .95h, .86h) * PhotoLight(position, surface.normal) * lerp(.4h, 1, surface.occlusion);

    // Mirrored
    half3 mirror = lerp(.04h, surface.albedo, surface.metal);
    half grazing = 1 - saturate(dot(surface.normal, view));
    half fresnel = grazing * grazing;
    fresnel *= fresnel * grazing;
    // At its edge a thing mirrors what is right behind it. The light of a place is an average that is brighter than that in the dark, so with
    // all of it wood gets a pale line around it
    fresnel *= 1 - EdgeInPlace * _PlaceShare * outside * (1 - surface.metal);
    half3 reflected = mirror + (max(1 - surface.roughness, mirror) - mirror) * fresnel;
    half3 mirrored = reflect(-view, half3(surface.normal));
    color += PropSurroundings(mirrored, surface.roughness, front, side, lamps) * reflected * surface.occlusion;
    // Only the kiosk and the solar system have a model sun
    UNITY_BRANCH
    if (_ModelSun.w > 0)
    {
        float3 toSun = _ModelSun.xyz - position;
        float3 sunDirection = toSun * rsqrt(max(dot(toSun, toSun), .0001));
        half3 sunlight = lamps.sun * ModelSunlight(toSun) * surface.occlusion;
        half sunFacing = saturate(dot(surface.normal, sunDirection) * .75h + .25h);
        color += surface.albedo * (1 - surface.metal) * sunlight * sunFacing;
        // The sun itself, small and sharp in brass, and wide and soft in wood
        half small = 1.6h / (.05h + surface.roughness * surface.roughness * 1.4h);
        color += reflected * sunlight * (PropLobe(mirrored, sunDirection, small) * lerp(1.7h, .32h, surface.roughness));
    }

    float3 halfway = normalize(direction + view);
    half alpha = max(surface.roughness * surface.roughness, .03h);
    half nh = saturate(dot(surface.normal, halfway));
    half lh = saturate(dot(direction, halfway));
    half d = nh * nh * (alpha * alpha - 1) + 1.0001h;
    half shine = min(alpha * alpha / (d * d * max(.1h, lh * lh) * (alpha * 4 + 2)), 12);
    return color + mirror * shine * power * facing;
}

half3 PropShade(PropSurface surface, float3 position, PropLamps lamps)
{
    return PropShade(surface, position, lamps, SunOn(position, surface.normal));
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
