using System;

/// <summary>
/// The time at the north pole of Uranus. The planet lies on its side, so the Sun comes up there only once in a year, and that year takes 84 of ours.
/// Years are written with a part behind them: 1986.07 is the end of January.
/// </summary>
public static class UranusYear
{
    /// <summary>Of our years.</summary>
    public const float Length = 84.02f;
    /// <summary>7 December.</summary>
    public const float Sunrise = 2007.93f;
    public const float Sunset = Sunrise + Length / 2;

    public const float Sputnik = 1957.76f;
    /// <summary>24 January. It was the only one that ever came here.</summary>
    public const float Voyager = 1986.07f;

    public static float Today
    {
        get
        {
            var now = DateTime.Now;
            return now.Year + (now.DayOfYear - 1) / (DateTime.IsLeapYear(now.Year) ? 366f : 365f);
        }
    }

    /// <summary>How far the Sun has gone round since it came up, in degrees. Below 0 is before that.</summary>
    public static float TurnOn(float year) => (year - Sunrise) / Length * 360;
}
