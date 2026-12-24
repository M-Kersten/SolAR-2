using UnityEngine;

/// <summary>
/// How a strike of lightning flickers: two flashes, the second one weaker, and then at least a second of rest. More than three
/// flashes in one second can make some people ill.
/// </summary>
public static class LightningFlash
{
    public const float Duration = .7f;

    private const float ShortestPause = 1;
    private const float SecondFlash = .22f;
    private const float SecondStrength = .6f;

    /// <param name="time">In seconds since it struck</param>
    /// <param name="fadeTime">Small and far away it is gone in a moment. Between big clouds the light lingers</param>
    public static float Strength(float time, float fadeTime)
    {
        var strength = Mathf.Exp(-time / fadeTime);
        if (time > SecondFlash)
            strength += SecondStrength * Mathf.Exp(-(time - SecondFlash) / fadeTime);

        return Mathf.Min(1, strength) * Mathf.InverseLerp(Duration, Duration - .1f, time);
    }

    public static WaitForSeconds Pause(float longest) => new(Random.Range(ShortestPause, longest));
}
