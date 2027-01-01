#ifndef SOLAR_LANTERN_LIGHT_INCLUDED
#define SOLAR_LANTERN_LIGHT_INCLUDED

// Light of the four lanterns on the rail of a lookout deck, on the deck itself, on what stands there and on the ground around it. There are no
// real lights: every pixel knows where the lanterns are. DeckLightView sets all of this.

/// How bright each of them is: behind the player on the left and on the right, and in front of them. All 0 by day
float4 _Lanterns;
/// From the world to the deck. That never has another size
float4x4 _ToDeck;
/// The same flames in the world, so a pixel doesn't have to turn itself to the deck: their X, their Z, and how high they all are
float4 _LanternsAtX;
float4 _LanternsAtZ;
float _LanternsAtY;
/// Where the wind blows the flames, on the deck. 1 is as hard as it gets
float4 _LanternWind;

/// The middles of the flames on the deck, in metres
static const float4 LanternsX = float4(-1.0536, 1.0536, -1.0536, 1.0536);
static const float4 LanternsZ = float4(-1.0536, -1.0536, 1.0536, 1.0536);
static const float LanternsY = .902;

static const half3 LanternColor = half3(1, .50, .17);
/// Closer to a flame than this, in metres squared, it doesn't get brighter
static const half LanternSize = .06h;
static const half LanternStrength = .21;

/// From 0 to 1: the wind blew them out. Set by DeckLightView, and 0 everywhere else
half _LanternsOut;

/// @param around The part of the light that also gets to a side that faces away from the lantern
half3 LanternLight(float3 positionWS, half3 normalWS, half around)
{
    half3 light = 0;
    UNITY_BRANCH
    if (any(_Lanterns))
    {
        // From here on these are short distances, for which half is enough
        half4 x = half4(_LanternsAtX - positionWS.x);
        half y = half(_LanternsAtY - positionWS.y);
        half4 z = half4(_LanternsAtZ - positionWS.z);
        half4 squared = x * x + y * y + z * z;
        half4 facing = saturate((normalWS.x * x + normalWS.y * y + normalWS.z * z) * rsqrt(squared) * (1 - around) + around);
        light = LanternColor * (LanternStrength * dot(_Lanterns, facing / (squared + LanternSize)));
    }
    return light;
}

half3 LanternLight(float3 positionWS, float3 normalWS)
{
    return LanternLight(positionWS, normalWS, .2h);
}

/// On the ground, for how that was painted without them. Under the deck it stays dark
half3 LanternsOnGround(float3 positionWS)
{
    // The lanterns stand around the middle of the deck
    float2 fromMiddle = positionWS.xz - float2(dot(_LanternsAtX, .25), dot(_LanternsAtZ, .25));
    float away = dot(fromMiddle, fromMiddle);
    half3 light = 0;
    // Further than 30 metres away nothing is left of it
    UNITY_BRANCH
    if (away > 1.5 * 1.5 && away < 30 * 30)
        light = LanternLight(positionWS, half3(0, 1, 0), .4h) * smoothstep(1.5, 1.85, sqrt(away));
    return light;
}

/// What is left of a painting when the lanterns are out, because their light is painted on the ground around the deck as well
half WithoutLanterns(float3 positionWS)
{
    float2 fromMiddle = positionWS.xz - float2(dot(_LanternsAtX, .25), dot(_LanternsAtZ, .25));
    return 1 - _LanternsOut * .88h / (1 + half(dot(fromMiddle, fromMiddle)) / 42);
}

#endif
