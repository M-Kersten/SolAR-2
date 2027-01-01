using System.Collections;
using UnityEngine;

/// <summary>
/// The parachute that brought Curiosity down. It lies over a few rocks, and the wind still plays with it. That is what the
/// player sees from far away. When they point at it, a strong wind blows it up once more.
/// </summary>
public class ParachuteView : SightView
{
    private const float RiseDuration = 2.4f;
    private const float HoldDuration = 2.6f;
    private const float FallDuration = 3;
    private const float HoldWobble = .06f;
    private const float DustPerSecond = 16;

    // The small winds in between
    private const float BreezeInterval = 9;
    private const float BreezeDuration = 4.5f;
    private const float BreezeStrength = .42f;

    /// <summary>How much faster the two waves in the cloth run in the strongest wind, in radians per second.</summary>
    private static readonly Vector2 HurryInWind = new(4, 5);

    private static readonly int Gust = Shader.PropertyToID("_Gust");
    private static readonly int Hurry = Shader.PropertyToID("_Hurry");

    [SerializeField]
    private ParticleSystem _dust;

    [SerializeField]
    private AudioSource _wind;

    private Vector2 _hurry;
    private float _dustToCome;
    private float _loudest;
    private bool _isShowing;

    protected override void Awake()
    {
        base.Awake();
        _loudest = _wind.volume;
    }

    public override IEnumerator Show()
    {
        _isShowing = true;
        _wind.Play();
        const float total = RiseDuration + HoldDuration + FallDuration;
        for (var time = 0f; time < total; time += Time.deltaTime)
        {
            var rise = Mathf.SmoothStep(0, 1, time / RiseDuration);
            var fall = Mathf.SmoothStep(0, 1, (time - RiseDuration - HoldDuration) / FallDuration);
            var strength = rise * (1 - fall);
            Blow(strength * (1 - HoldWobble + HoldWobble * Mathf.Sin(time * 5)));
            _wind.volume = _loudest * strength;
            BringDust(strength);
            yield return null;
        }

        Restore();
    }

    public override void Restore()
    {
        base.Restore();
        _isShowing = false;
        _wind.Stop();
        Blow(0);
    }

    private void Blow(float strength)
    {
        // Added up here, because the wind changes all the time. After a full turn a wave is where it was
        _hurry.x = Mathf.Repeat(_hurry.x + HurryInWind.x * strength * Time.deltaTime, 2 * Mathf.PI);
        _hurry.y = Mathf.Repeat(_hurry.y + HurryInWind.y * strength * Time.deltaTime, 2 * Mathf.PI);
        SkinOf(0).SetFloat(Gust, strength);
        SkinOf(0).SetVector(Hurry, _hurry);
    }

    private void BringDust(float strength)
    {
        _dustToCome += DustPerSecond * strength * Time.deltaTime;
        while (_dustToCome >= 1)
        {
            _dustToCome--;
            _dust.Emit(1);
        }
    }

    protected override void Update()
    {
        base.Update();
        if (_isShowing)
            return;

        var time = Time.time % BreezeInterval / BreezeDuration;
        Blow(time < 1 ? BreezeStrength * Mathf.Pow(Mathf.Sin(time * Mathf.PI), 2) : 0);
    }
}
