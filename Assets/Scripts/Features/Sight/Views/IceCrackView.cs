using System;
using System.Collections;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// The ice of Europa. When the player points at it, Jupiter pulls: a deep crack tears further, past the deck on both sides, with
/// a cloud of crystals. After a while the ice closes again, because the moon goes around and Jupiter pulls less.
/// </summary>
public class IceCrackView : SightView
{
    // In seconds
    private const float RumbleDuration = 1.1f;
    private const float TearDuration = 3.6f;
    private const float WonderTime = 1.6f;
    private const float OpenTime = 16;
    private const float ClosingDuration = 7;
    private const float FreshDuration = 5;

    /// <summary>Ice doesn't tear evenly: it holds, and then it gives way.</summary>
    private const int Jerks = 5;
    private const float Hold = .72f;

    private const float CrystalsPerMetre = 60;
    private const float ShakeStrength = .55f;
    private const float BuzzInterval = .08f;

    private static readonly int Front = Shader.PropertyToID("_Front");
    private static readonly int Flash = Shader.PropertyToID("_Flash");
    private static readonly int Glow = Shader.PropertyToID("_Glow");

    [SerializeField, Tooltip("The ground with the crack in it")]
    private Renderer _torn;

    [SerializeField, Tooltip("They jump out of the crack where it tears")]
    private ParticleSystem _crystals;

    [SerializeField]
    private AudioSource _rumbleSound;

    [SerializeField]
    private AudioSource _crackSound;

    [SerializeField, Tooltip("Where the crack goes. The start and the end say when it gets there, from 0 to 1")]
    private Tear[] _tears;

    private MaterialPropertyBlock _look;
    /// <summary>How far the crack has come.</summary>
    private float _front;
    private float _fresh;
    private float _openFor;
    private float _buzzAt;
    private bool _isTearing;

    protected override void Awake()
    {
        base.Awake();
        _look = new MaterialPropertyBlock();
        ShowCrack();
    }

    /// <summary>The crack has to be closed before it can tear again.</summary>
    protected override bool CanChoose(int choice) => _front <= 0 && !_isTearing;

    public override IEnumerator Show()
    {
        _isTearing = true;
        _rumbleSound.Play();
        for (var time = 0f; time < RumbleDuration; time += Time.deltaTime)
        {
            Buzz(time / RumbleDuration * .6f);
            yield return null;
        }

        _crackSound.Play();
        _fresh = 1;
        for (var time = 0f; time < TearDuration; time += Time.deltaTime)
        {
            TearTo(InJerks(time / TearDuration));
            yield return null;
        }

        TearTo(1);
        _isTearing = false;
        _openFor = 0;
        yield return new WaitForSeconds(WonderTime);
    }

    public override void Restore()
    {
        base.Restore();
        _crystals.Clear();
        _rumbleSound.Stop();
        (_front, _fresh, _isTearing) = (0, 0, false);
        ShowCrack();
    }

    protected override void Update()
    {
        base.Update();
        if (_front <= 0)
        {
            // The crack that is there already gives light while the player points at it
            _torn.enabled = SkinOf(0).GetFloat(Glow) > .004f;
            return;
        }

        _fresh = Mathf.MoveTowards(_fresh, _isTearing ? 1 : 0, Time.deltaTime / FreshDuration);
        if (!_isTearing)
        {
            _openFor += Time.deltaTime;
            if (_openFor > OpenTime)
                _front = Mathf.MoveTowards(_front, 0, Time.deltaTime / ClosingDuration);
        }

        ShowCrack();
    }

    private static float InJerks(float passed)
    {
        var jerk = Mathf.Floor(passed * Jerks);
        var inside = passed * Jerks - jerk;
        var given = Mathf.Lerp(inside * (1 - Hold), 1, Mathf.SmoothStep(0, 1, (inside - .35f) / .4f));
        return Mathf.Min(1, (jerk + given) / Jerks);
    }

    private void TearTo(float front)
    {
        foreach (var tear in _tears)
            Spray(tear, _front, front);
        Buzz(Mathf.Clamp01((front - _front) / Mathf.Max(Time.deltaTime, .001f) * 2));
        _front = front;
    }

    /// <summary>Crystals along the part of the crack that tears in this frame.</summary>
    private void Spray(Tear tear, float from, float to)
    {
        var start = Mathf.InverseLerp(tear.Start, tear.End, from);
        var end = Mathf.InverseLerp(tear.Start, tear.End, to);
        if (end <= start)
            return;

        var (first, last) = (tear.At(start), tear.At(end));
        var count = Vector3.Distance(first, last) * CrystalsPerMetre;
        var whole = Mathf.FloorToInt(count) + (Random.value < count % 1 ? 1 : 0);
        for (var i = 0; i < whole; i++)
        {
            _crystals.transform.localPosition = Vector3.Lerp(first, last, Random.value);
            _crystals.Emit(1);
        }
    }

    private void Buzz(float strength)
    {
        if (strength <= .02f || Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(ShakeStrength * strength, BuzzInterval);
    }

    private void ShowCrack()
    {
        _torn.enabled = _front > 0;
        // A bit further than the last place, or that would stay half closed
        _look.SetFloat(Front, _front * 1.05f);
        _look.SetFloat(Flash, _fresh);
        _torn.SetPropertyBlock(_look);
    }

    /// <summary>One of the cracks, as a line over the ground.</summary>
    [Serializable]
    private class Tear
    {
        [Tooltip("Measured from the parent of the crystals")]
        public Vector3[] Points;
        public float Start;
        public float End = 1;

        public Vector3 At(float part)
        {
            var place = Mathf.Clamp01(part) * (Points.Length - 1);
            var i = Mathf.Min((int)place, Points.Length - 2);
            return Vector3.Lerp(Points[i], Points[i + 1], place - i);
        }
    }
}
