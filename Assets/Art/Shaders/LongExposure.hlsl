#ifndef SOLAR_LONG_EXPOSURE_INCLUDED
#define SOLAR_LONG_EXPOSURE_INCLUDED

/// From light on the film to a picture. The first light does most, and nothing gets brighter than the paper
half3 Develop(half3 light)
{
    return 1 - exp(-light * 2.1);
}

#endif
