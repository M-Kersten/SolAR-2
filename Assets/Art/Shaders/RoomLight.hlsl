#ifndef SOLAR_ROOM_LIGHT_INCLUDED
#define SOLAR_ROOM_LIGHT_INCLUDED

// The light in the player's own room. The game never gets the picture of the room: the headset puts it behind everything.
// So all it can do is hide a part of the room, which is alpha, and add light to it, which is color. All of this is set by
// PassthroughView.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

/// From the player to the sun, or to the light that is going to be the sun
float3 _RoomSun;

/// How much of the room is hidden: around the sun (X), and to the sides and behind the player (Y). Before the sun rises
/// even more is hidden (Z), until its light gets there
half3 _RoomDark;

/// The light that goes through the room when the sun rises: how far it is in radians (X), and how much brighter
/// than the light around the sun (Y)
half2 _RoomWave;

/// Sunlight on the walls around the sun
half3 _RoomGlow;

static const half RoomWaveWidth = .35h;

half4 RoomLight(float3 direction, float2 pixel)
{
    float facing = dot(normalize(direction), _RoomSun);
    half aside = saturate(1 - facing);
    half hidden = lerp(_RoomDark.x, _RoomDark.y, aside * (2 - aside));

    half fromWave = acos(clamp(facing, -1, 1)) - _RoomWave.x;
    hidden = lerp(hidden, 1, _RoomDark.z * smoothstep(-RoomWaveWidth, RoomWaveWidth, fromWave));

    half crest = fromWave / RoomWaveWidth;
    half3 light = _RoomGlow * (exp(-aside * 14) + _RoomWave.y * exp(-crest * crest));

    // Alpha has few steps, and a dark wall shows each of them as a line
    half noise = (InterleavedGradientNoise(pixel, 0) - .5h) / 255;
    return half4(light, hidden + noise * step(.004h, hidden));
}

#endif
