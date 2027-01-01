using System;
using UnityEngine;

/// <summary>
/// The light that comes from all sides in a place: from its sky, its ground and its clouds. Whoever is there gets that light
/// too, or they look like a sticker on the painting. Measured in the painting with light_of_places.py.
/// </summary>
[Serializable]
public struct PlaceLight
{
    private static readonly int PlaceRed = Shader.PropertyToID("_PlaceRed");
    private static readonly int PlaceGreen = Shader.PropertyToID("_PlaceGreen");
    private static readonly int PlaceBlue = Shader.PropertyToID("_PlaceBlue");
    private static readonly int PlaceShare = Shader.PropertyToID("_PlaceShare");
    private static readonly int PlaceOwn = Shader.PropertyToID("_PlaceOwn");

    // Eyes get used to the dark. With less light than this somebody is shown brighter than they are, but only so many times
    private const float Dusk = .1f;
    private const float MostBrighter = 2.5f;

    // Of the light that the robot brings itself. In the dark it would look like a lamp with all of it
    private const float OwnByDay = .4f;
    private const float OwnInTheDark = .24f;

    private static readonly Vector3 Luminance = new(.2126f, .7152f, .0722f);

    [Tooltip("The average of all sides, in red, green and blue")]
    public Vector3 Average;

    [Tooltip("The direction that there is more red light from, and how much more. The player looks along Z on arrival")]
    public Vector3 Red;

    public Vector3 Green;
    public Vector3 Blue;

    /// <summary>From now on this is the light in the place where the player is.</summary>
    /// <param name="turn">Of the painting</param>
    /// <param name="lanterns">Light from below that is not in the painting</param>
    /// <param name="clouds">Light from the clouds that the player flies through</param>
    /// <param name="cover">How thick those are: 0 = nothing, 1 = nothing else to see</param>
    public readonly void Shine(Quaternion turn, Vector3 lanterns = default, Color clouds = default, float cover = 0)
    {
        var inClouds = clouds.linear;
        var average = Vector3.Lerp(Average, new Vector3(inClouds.r, inClouds.g, inClouds.b), cover);
        var brightness = Vector3.Dot(average, Luminance);
        // A place without a painting has no light of its own
        if (brightness <= 0)
        {
            TurnOff();
            return;
        }

        var gain = Mathf.Clamp(Dusk / brightness, 1, MostBrighter);
        // From below is the same as half of it from everywhere, and more for what is turned down
        var fromBelow = lanterns * .5f;
        average = average * gain + fromBelow;
        gain *= 1 - cover;
        Shader.SetGlobalVector(PlaceRed, WithAverage(turn * Red * gain + Vector3.down * fromBelow.x, average.x));
        Shader.SetGlobalVector(PlaceGreen, WithAverage(turn * Green * gain + Vector3.down * fromBelow.y, average.y));
        Shader.SetGlobalVector(PlaceBlue, WithAverage(turn * Blue * gain + Vector3.down * fromBelow.z, average.z));
        Shader.SetGlobalFloat(PlaceOwn, Mathf.Lerp(OwnInTheDark, OwnByDay, brightness / Dusk));
        Shader.SetGlobalFloat(PlaceShare, 1);
    }

    /// <summary>The light on the way from one time of the day to another.</summary>
    /// <param name="passed">0 = the first one, 1 = the second one. More than 1 is brighter than that</param>
    public static PlaceLight Lerp(in PlaceLight from, in PlaceLight to, float passed) => new()
    {
        Average = Vector3.LerpUnclamped(from.Average, to.Average, passed),
        Red = Vector3.LerpUnclamped(from.Red, to.Red, passed),
        Green = Vector3.LerpUnclamped(from.Green, to.Green, passed),
        Blue = Vector3.LerpUnclamped(from.Blue, to.Blue, passed),
    };

    /// <summary>In space everybody brings their own light.</summary>
    public static void TurnOff() => Shader.SetGlobalFloat(PlaceShare, 0);

    private static Vector4 WithAverage(Vector3 slope, float average) => new(slope.x, slope.y, slope.z, average);
}
