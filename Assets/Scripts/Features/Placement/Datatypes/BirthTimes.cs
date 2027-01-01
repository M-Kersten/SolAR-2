/// <summary>
/// When everything happens while the planets are born. The picture, the music, the light in the room and what the robot tells
/// all follow this. All times are in seconds after the sun starts to shine, so what comes before that is less than 0.
/// </summary>
public class BirthTimes
{
    /// <summary>
    /// The robot explains what happens, and the music was made for this: it has a beat every half second. The sun starts to
    /// shine on its first loud beat, every planet is born on a beat, and they come to rest on the last chord. Change
    /// Docs/Sound/source/birth_music.py together with it.
    /// </summary>
    public static readonly BirthTimes First = new()
    {
        Breath = 4,
        DiscReady = 4.6f,
        Births = new[] { 6f, 7, 8, 9, 12, 13, 14, 15 },
        Rounds = new[] { 5.3f, 3.9f, 2.7f, 2.1f, 1.1f, 1, .9f, .85f },
        SettleFrom = 15.5f,
        Rest = 20,
        End = 22,
        Pace = 1,
        Spin = 1.8f,
        Lines = new[] { -3.7f, .5f, 5.3f, 9.95f }
    };

    /// <summary>The player knows what comes, and nobody explains anything.</summary>
    public static readonly BirthTimes Again = new()
    {
        Breath = .9f,
        DiscReady = 1.3f,
        Births = new[] { 2.6f, 3.2f, 3.75f, 4.25f, 4.7f, 5.15f, 5.55f, 5.95f },
        Rounds = new[] { 2.6f, 1.9f, 1.3f, 1, .65f, .6f, .6f, .6f },
        SettleFrom = 5.6f,
        Rest = 9.6f,
        End = 11.6f,
        Pace = 2,
        Spin = 1,
        Lines = new float[0]
    };

    /// <summary>How long the sun draws in the light, before it starts to shine.</summary>
    public float Breath { get; private set; }

    /// <summary>All dust has fallen together into a flat disk.</summary>
    public float DiscReady { get; private set; }

    /// <summary>For each planet, from the sun outwards.</summary>
    public float[] Births { get; private set; }

    /// <summary>They go around at least so many times. A planet far from the sun is slower.</summary>
    public float[] Rounds { get; private set; }

    /// <summary>Until then the disk is at an angle, so that the player looks down on it. After that it settles flat.</summary>
    public float SettleFrom { get; private set; }

    /// <summary>All planets are in their place, and the player can point at them.</summary>
    public float Rest { get; private set; }

    /// <summary>The dust that was left has blown away.</summary>
    public float End { get; private set; }

    /// <summary>From the moment that the sun shines, everything goes so much faster.</summary>
    public float Pace { get; private set; }

    /// <summary>How fast the dust turns when it has just become a disk, where 1 is normal.</summary>
    public float Spin { get; private set; }

    /// <summary>When the robot says each of its lines.</summary>
    public float[] Lines { get; private set; }

    /// <summary>In real seconds, from the moment that the player let go of the sun until all planets are in their place.</summary>
    public float Duration => Breath + Rest / Pace;
}
