using System;
using System.Collections;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// Lightning between the clouds around the player. The light of each strike on all those clouds is painted, so here it only
/// has to be made brighter and darker.
/// </summary>
public class ThunderstormView : MonoBehaviour
{
    private const float LongestPause = 4.5f;
    private const float FadeTime = .11f;
    private const float WeakestStrike = .7f;

    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int LightningShine = Shader.PropertyToID("_LightningShine");

    [SerializeField, Tooltip("In the order of the channels of the picture: red, green, blue, alpha")]
    private Strike[] _strikes;

    [SerializeField, Tooltip("The first ones after the player gets here, or they could miss the best one")]
    private int[] _firstStrikes;

    private IEnumerator Start()
    {
        foreach (var strike in _firstStrikes)
            yield return Flash(strike);

        var last = _firstStrikes[^1];
        while (true)
        {
            // Never twice in the same cloud
            last = (last + Random.Range(1, _strikes.Length)) % _strikes.Length;
            yield return Flash(last);
        }
    }

    private void OnDestroy() => Show(0, 0);

    private IEnumerator Flash(int number)
    {
        yield return LightningFlash.Pause(LongestPause);

        var strike = _strikes[number];
        strike.Thunder.pitch = Random.Range(.85f, 1.1f);
        strike.Thunder.PlayDelayed(strike.ThunderDelay);
        var strongest = Random.Range(WeakestStrike, 1);
        for (var time = 0f; time < LightningFlash.Duration; time += Time.deltaTime)
        {
            Show(number, strongest * LightningFlash.Strength(time, FadeTime));
            yield return null;
        }

        Show(number, 0);
    }

    private void Show(int number, float strength)
    {
        var strikes = Vector4.zero;
        strikes[number] = strength;
        Shader.SetGlobalVector(StrikeLight, strikes);
        Shader.SetGlobalVector(LightningShine, _strikes[number].Shine * strength);
    }

    [Serializable]
    private struct Strike
    {
        [Tooltip("Light on the deck, the signs and the wisps when it strikes. More when it is close")]
        public Vector4 Shine;
        public AudioSource Thunder;
        [Tooltip("In seconds. Sound is slower than light, so far away it takes longer")]
        public float ThunderDelay;
    }
}
