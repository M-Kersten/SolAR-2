using System;

/// <summary>
/// The Sun in the sky of Mercury, at one of the few places where it comes up twice. The planet turns slowly, and its way around the Sun is an
/// oval. Close to the Sun it flies so fast that the Sun seems to go back for eight days. Days are days on Earth, counted from when the planet is
/// closest to the Sun.
/// </summary>
public static class MercurySun
{
    /// <summary>The Sun stands still here, and then it goes back.</summary>
    public const float FirstStop = -4.05f;
    /// <summary>It stands still once more, and then it comes up for good.</summary>
    public const float SecondStop = 4.05f;

    private const double DaysInYear = 87.969;
    private const double DaysInTurn = 58.646;
    /// <summary>Of its way around the Sun: 0 is a circle.</summary>
    private const double Ovalness = .2056;
    /// <summary>To the Sun, when the Earth is 1 away from it.</summary>
    private const double AverageDistance = .3871;
    /// <summary>In degrees.</summary>
    private const double RadiusFromEarth = .2666;
    /// <summary>In degrees. Two thirds of the Sun come up before it stops, and later all of it is gone again.</summary>
    private const double PlaceOnPlanet = -.35;

    /// <summary>The middle of the Sun above the horizon, in degrees.</summary>
    public static float HeightOn(float day) => (float)(TurnOn(day) - PlanetOn(day).Angle + PlaceOnPlanet);

    /// <summary>In degrees.</summary>
    public static float RadiusOn(float day) => (float)(RadiusFromEarth / PlanetOn(day).Distance);

    /// <summary>How far the stars have come up, in degrees.</summary>
    public static float TurnOn(float day) => (float)(360 * day / DaysInTurn);

    /// <summary>Where the planet is on its way around the Sun, in degrees, and how far away from it.</summary>
    private static (double Angle, double Distance) PlanetOn(float day)
    {
        // Kepler found out how this works, but there is no sum that gives the answer at once. Every round comes closer
        var time = 2 * Math.PI * day / DaysInYear;
        var middle = time;
        for (var i = 0; i < 6; i++)
            middle -= (middle - Ovalness * Math.Sin(middle) - time) / (1 - Ovalness * Math.Cos(middle));

        var angle = 2 * Math.Atan2(Math.Sqrt(1 + Ovalness) * Math.Sin(middle / 2), Math.Sqrt(1 - Ovalness) * Math.Cos(middle / 2));
        return (angle * 180 / Math.PI, AverageDistance * (1 - Ovalness * Math.Cos(middle)));
    }
}
