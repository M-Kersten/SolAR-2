using UnityEngine;

/// <summary>
/// The wave that a small moon pulls through the ring of Saturn beside it, for whoever surfs on it. The ice itself has the same one in RingWaves.hlsl: change
/// them together. Everything is in metres.
/// </summary>
public readonly struct RingWake
{
    private const float WaveHeight = 3.3f;
    private const float FirstPeak = 10;
    private const float PeakDistance = 13;
    private const float FadeLength = 70;
    private const float WaveWidth = 2.6f;
    private const float WaveLean = .8f;

    // Where it curls over
    private const float TunnelStart = 21;
    private const float TunnelEnd = 40;
    private const float TunnelHeight = 3.4f;
    private const float TunnelWidth = 1.8f;
    private const float TunnelLean = 1.3f;

    private const float SmallStep = .05f;

    /// <param name="moonAhead">How far the moon is ahead of the player, along the gap</param>
    /// <param name="strength">From 0 to 1</param>
    /// <param name="curl">From 0 to 1: how far the wave curls over into a tunnel</param>
    public RingWake(float moonAhead, float strength, float curl) => (MoonAhead, Strength, Curl) = (moonAhead, strength, curl);

    public float MoonAhead { get; }
    public float Strength { get; }
    public float Curl { get; }

    /// <summary>Where the ice is.</summary>
    /// <param name="along">The gap, from the player</param>
    /// <param name="depth">How far into the ring, away from the gap</param>
    /// <returns>Away from the edge of the gap (X), and up (Y). The wave leans over, so the first is a bit more than the depth</returns>
    public Vector2 PlaceOf(float along, float depth)
    {
        var behind = MoonAhead - along;
        var curl = CurlAt(behind);
        var past = Mathf.Max(0, behind - FirstPeak);
        var peaks = .74f + .26f * Mathf.Cos((behind - FirstPeak) * 2 * Mathf.PI / PeakDistance);
        var highest = Strength * WaveHeight * Smooth(-4, FirstPeak, behind) * Mathf.Exp(-past / FadeLength) * peaks;
        highest = Mathf.Lerp(highest, TunnelHeight, curl);
        var crest = 1.3f + .02f * past + .2f * curl;
        var outside = depth - crest;
        var slope = outside < 0
            ? 1 - .3f * (outside / crest) * (outside / crest)
            : Mathf.Exp(-Mathf.Pow(outside / Mathf.Lerp(WaveWidth, TunnelWidth, curl), 1.35f));
        var height = highest * slope;
        var part = height / WaveHeight;
        return new Vector2(depth + Mathf.Lerp(WaveLean, TunnelLean, curl) * part * part, height);
    }

    /// <summary>From 0 to 1: the player is in the tunnel.</summary>
    public float CurlHere => CurlAt(MoonAhead);

    /// <summary>How steep the ice is under the player: along the gap (X) and away from it (Y).</summary>
    public Vector2 SlopeAt(float depth)
    {
        var here = PlaceOf(0, depth);
        var further = PlaceOf(0, depth + SmallStep) - here;
        return new Vector2((PlaceOf(SmallStep, depth).y - here.y) / SmallStep, further.y / Mathf.Max(further.x, SmallStep / 4));
    }

    /// <summary>The other way around: how far into the ring the ice is that is so far away from the edge.</summary>
    public float DepthOf(float along, float away)
    {
        var depth = away;
        // It leans over by at most 1.3 metres, so this comes closer every time
        for (var i = 0; i < 6; i++)
            depth += (away - PlaceOf(along, depth).x) * .7f;
        return depth;
    }

    private float CurlAt(float behind)
    {
        return Curl * Smooth(TunnelStart, TunnelStart + 4, behind) * (1 - Smooth(TunnelEnd - 5, TunnelEnd, behind));
    }

    private static float Smooth(float from, float to, float value) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, value));
}
