#ifndef SOLAR_FIRE_INCLUDED
#define SOLAR_FIRE_INCLUDED

/// The light of something hot: dark red first, then orange, and yellow at 1
half3 Fire(half heat)
{
    half hot = heat * heat;
    return half3(1.55h * heat, 1.05h * hot, .55h * hot * hot * heat) * (.22h + .9h * heat);
}

#endif
