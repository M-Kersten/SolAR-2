#ifndef SOLAR_SEA_ROCKS_INCLUDED
#define SOLAR_SEA_ROCKS_INCLUDED

// The rocks around the deck on the bottom of the sea (LEDGE in stop_sea.py), so that no fish swims through them.

/// Where a rock is around the deck (radians, 0 is ahead), how wide it is that way, and how high above the floor of the deck (metres)
static const float3 SeaRock[3] = { float3(1.22, .92, 2.55), float3(-1.45, .95, 1.35), float3(2.93, .75, 1.05) };

/// The lowest that a fish can swim there, in metres above the floor of the deck
float AboveTheRocks(float around)
{
    float lowest = 0;
    for (int i = 0; i < 3; i++)
    {
        float away = abs(frac((around - SeaRock[i].x) * INV_TWO_PI + .5) - .5) * TWO_PI;
        lowest = max(lowest, SeaRock[i].z * smoothstep(SeaRock[i].y + .75, SeaRock[i].y - .1, away));
    }

    return lowest;
}

/// Over the rocks without a corner in the way of a fish
float LiftOverRocks(float height, float around)
{
    float lowest = AboveTheRocks(around);
    float more = max(lowest - height + .5, 0);
    return height < lowest - .5 ? lowest : height + more * more * .5;
}

#endif
