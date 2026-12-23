#ifndef SOLAR_MASCOT_LED_INCLUDED
#define SOLAR_MASCOT_LED_INCLUDED

struct Led
{
    float2 center;  // the middle of the LED under this pixel: read the picture here, so that an LED is lit as a whole
    half light;     // how much of this pixel the LED covers
    half detail;    // 1 = single LEDs are visible, 0 = they are too small on the screen and melt together
    float pixel;    // the size of a pixel, in LEDs
};

/// position counts in LEDs. Below about three pixels per LED a grid shimmers in a headset, so it fades out there.
Led LedAt(float2 position)
{
    Led led;
    float2 size = fwidth(position);
    led.pixel = max(max(size.x, size.y), 1e-4);
    led.detail = 1 - smoothstep(.32, .58, led.pixel);
    led.center = floor(position) + .5;

    float2 corner = abs(position - led.center) - .22;
    float edge = length(max(corner, 0)) + min(max(corner.x, corner.y), 0) - .19;
    led.light = lerp(.64h, saturate(.5 - edge / led.pixel), led.detail);
    return led;
}

#endif
