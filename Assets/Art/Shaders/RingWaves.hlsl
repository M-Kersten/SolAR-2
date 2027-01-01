#ifndef SOLAR_RING_WAVES_INCLUDED
#define SOLAR_RING_WAVES_INCLUDED

// The rings of Saturn on both sides of a narrow gap, and the waves that a small moon in that gap pulls through both edges. The near ring is slower than the
// moon, so there the waves are behind it, like those of a speedboat. The far ring is faster, and has them ahead of the moon.
// In the object, X goes along the gap, the way everything goes around Saturn, and the player is at X = 0. Z goes across the gap, to the planet.
// RingWake.cs has the same wave, for whoever surfs on it. Change them together.

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

/// Set by RingWakeView. How far ahead of the player the moon is (X, metres), how strong its waves are (Y, 0 to 1), how far the wave curls over into a
/// tunnel (Z, 0 to 1), and how far the ice has streamed by (W, metres). After StreamLength that starts again
float4 _Wake;

/// Everything that streams along with the ice has to fit in this, or it jumps
static const float StreamLength = 600;

// The wave in the near ring, in metres
static const float WaveHeight = 3.3;
static const float FirstPeak = 10;
static const float PeakDistance = 13;
static const float FadeLength = 70;
static const float WaveWidth = 2.6;
static const float WaveLean = .8;
/// Where it curls over the player. This far behind the moon it starts and ends
static const float TunnelStart = 21;
static const float TunnelEnd = 40;
static const float TunnelHeight = 3.4;
static const float TunnelWidth = 1.8;
static const float TunnelLean = 1.3;
/// The ring goes around the planet, so far away it bends
static const float Bend = 1 / (2 * 1600.0);

/// 0 to 1: how far the wave curls over here
float CurlAt(float behind)
{
    return _Wake.z * smoothstep(TunnelStart, TunnelStart + 4, behind) * (1 - smoothstep(TunnelEnd - 5, TunnelEnd, behind));
}

/// The highest line of the wave: how far into the ring that is (X), and how high (Y)
float2 CrestAt(float behind, float curl)
{
    float past = max(0, behind - FirstPeak);
    float peaks = .74 + .26 * cos((behind - FirstPeak) * TWO_PI / PeakDistance);
    float height = _Wake.y * WaveHeight * smoothstep(-4, FirstPeak, behind) * exp(-past / FadeLength) * peaks;
    return float2(1.3 + .02 * past + .2 * curl, lerp(height, TunnelHeight, curl));
}

/// @param depth How far into the ring, away from the gap
/// @param loose 0 to 1: how loose the ice is there
float3 OnNearRing(float along, float depth, float edge, out float loose)
{
    float behind = _Wake.x - along;
    float curl = CurlAt(behind);
    float2 crest = CrestAt(behind, curl);
    float past = depth - crest.x;
    float inside = past / crest.x;
    float slope = past < 0 ? 1 - .3 * inside * inside : exp(-pow(abs(past / lerp(WaveWidth, TunnelWidth, curl)), 1.35));
    float height = crest.y * slope;
    float high = height / WaveHeight;
    loose = saturate(high) * exp(-past * past * 1.5);
    return float3(along, height, edge - depth - lerp(WaveLean, TunnelLean, curl) * high * high + along * along * Bend);
}

float3 OnFarRing(float along, float depth, float edge, out float loose)
{
    float ahead = along - _Wake.x;
    // A chip can say that a sine is just below -1, and it has no power of that
    float peaks = pow(saturate(.5 + .5 * sin(ahead * TWO_PI / 7)), 2.5);
    float high = _Wake.y * smoothstep(0, 6, ahead) * exp(-max(0, ahead) / 30) * peaks * exp(-depth / 3);
    loose = high;
    return float3(along, 2.2 * high, edge + depth + .5 * high + along * along * Bend);
}

/// Where this piece of ice is, in the object
/// @param edges Where the near edge (X) and the far edge (Y) of the gap are, across it
float3 OnRing(float along, float depth, float isFar, float2 edges, out float loose)
{
    if (isFar > .5)
        return OnFarRing(along, depth, edges.y, loose);
    return OnNearRing(along, depth, edges.x, loose);
}

/// Which way the ice faces there, up
float3 FaceOfRing(float along, float depth, float isFar, float2 edges, float3 here)
{
    // Far away the corners of the mesh are further apart too
    float aside = .05 + abs(along) * .01, deeper = .04 + depth * .02;
    float loose;
    float3 next = OnRing(along + aside, depth, isFar, edges, loose) - here;
    float3 further = OnRing(along, depth + deeper, isFar, edges, loose) - here;
    return normalize(cross(next, further) * (isFar > .5 ? -1 : 1));
}

// The tunnel: half of an ellipse. How far into the ring its middle is, how high, and how wide and high it is itself. In metres
static const float2 ArchMiddle = float2(4.5, 1.8);
static const float2 ArchRadius = float2(2.75, 2.35);
/// From the highest line of the wave, over the top, to the ring on the other side. In radians, from the side of the gap
static const float ArchFrom = .62;
static const float ArchTo = 3.75;
/// How much of the way the ice does per second
static const float ArchSpeed = .17;

/// The middle of the tunnel, along the gap
float MiddleOfTunnel()
{
    return _Wake.x - (TunnelStart + TunnelEnd) * .5;
}

/// @param over From 0 to 1: how far over the arch
/// @param outside How far outside the arch, in metres
float3 OnArch(float along, float over, float outside, float edge)
{
    float angle = lerp(ArchFrom, ArchTo, over);
    float2 arch = ArchMiddle + (ArchRadius + outside) * float2(-cos(angle), sin(angle));
    // While it grows it is a small arch that starts at the highest line of the wave
    float curl = CurlAt(_Wake.x - along);
    float2 crest = CrestAt(_Wake.x - along, curl);
    float high = crest.y / WaveHeight;
    crest.x += lerp(WaveLean, TunnelLean, curl) * high * high;
    float2 start = ArchMiddle + ArchRadius * float2(-cos(ArchFrom), sin(ArchFrom));
    float grown = smoothstep(0, 1, curl);
    arch = start + (arch - start) * lerp(.15, 1, grown) + (crest - start) * (1 - grown);
    return float3(along, arch.y, edge - arch.x + along * along * Bend);
}

/// How bright the Sun makes ice that faces this way. It shines through the lumps a bit, so the other side isn't black
half SunOnIce(half3 face, half3 toSun)
{
    half facing = dot(face, toSun);
    return max(facing, 0) + max(-facing, 0) * .38h;
}

#endif
