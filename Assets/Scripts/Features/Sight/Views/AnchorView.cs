using System.Collections;
using UnityEngine;

/// <summary>
/// An anchor on a very long chain, on the rail of the deck. The player pulls the lever and it falls into Jupiter. It never comes to
/// the ground, because there is none. When it comes up again it is so hot that it steams.
/// </summary>
public class AnchorView : SightView
{
    // In metres and seconds. On Jupiter everything falls two and a half times as fast as on Earth
    private const float Gravity = 24.8f;
    private const float FastestFall = 13;
    private const float FallDuration = 7;
    private const float FastestRise = 15;
    private const float RiseDuration = 6.4f;
    private const float LeverDuration = .38f;
    private const float LeverAngle = 96;
    private const float WonderTime = 1.1f;
    private const float SteamDuration = 7;
    /// <summary>From here on the gas hides it.</summary>
    private const float Deepest = 74;
    private const float SteamsFrom = 15;

    // The end of the chain pulls at the whole deck
    private const float JerkStrength = .9f;
    private const float JerkDuration = .22f;
    private const float RattleBuzz = .34f;
    private const float BuzzInterval = .06f;
    private const float Tremble = .012f;
    private const float TrembleSpeed = 41;
    private const float TrembleFade = 3.4f;

    // The wind lets the anchor swing: how far for every metre of chain. A long chain swings less and slower
    private const float SwingReach = .055f;
    private const float SwingSpeed = 1.15f;
    private const float FallingSwing = .12f;

    private static readonly int Phase = Shader.PropertyToID("_Phase");
    private static readonly int End = Shader.PropertyToID("_End");
    private static readonly int Swing = Shader.PropertyToID("_Swing");

    [SerializeField]
    private Transform _lever;

    [SerializeField, Tooltip("It turns around its own X")]
    private Transform _drum;

    [SerializeField]
    private float _drumRadius = .043f;

    [SerializeField, Tooltip("The chain runs over it")]
    private Transform _wheel;

    [SerializeField]
    private float _wheelRadius = .026f;

    [SerializeField, Tooltip("From the drum over the wheel and down. Its shader puts every link in its place")]
    private Renderer _chain;

    [SerializeField, Tooltip("After this many metres the chain looks the same again")]
    private float _link = .054f;

    [SerializeField, Tooltip("From the top of the wheel to where the chain starts to hang")]
    private float _overWheel = .044f;

    [SerializeField, Tooltip("As long as the chain hangs when the anchor is up")]
    private float _shortest = .06f;

    [SerializeField, Tooltip("Its origin is the ring that the chain holds")]
    private Transform _anchor;

    [SerializeField, Tooltip("On the anchor")]
    private ParticleSystem _steam;

    [SerializeField]
    private AudioSource _leverSound;

    [SerializeField, Tooltip("A loop. It gets faster with the chain")]
    private AudioSource _rattleSound;

    [SerializeField, Tooltip("The end of the chain")]
    private AudioSource _jerkSound;

    [SerializeField, Tooltip("A loop, for when it comes up")]
    private AudioSource _motorSound;

    [SerializeField]
    private AudioSource _steamSound;

    private Quaternion _leverUp;
    private Quaternion _drumStart;
    private Quaternion _wheelStart;
    private Vector3 _anchorPlace;
    private MaterialPropertyBlock _look;
    private float _rattle;
    private float _hum;
    /// <summary>How many metres of the chain are out.</summary>
    private float _out;
    private float _speed;
    private float _tremble;
    private float _sway;
    private float _buzzAt;
    private float _steaming;

    protected override void Awake()
    {
        base.Awake();
        (_leverUp, _drumStart, _wheelStart) = (_lever.localRotation, _drum.localRotation, _wheel.localRotation);
        _anchorPlace = _anchor.localPosition;
        _look = new MaterialPropertyBlock();
        (_rattle, _hum) = (_rattleSound.volume, _motorSound.volume);
        ShowChain();
    }

    public override IEnumerator Show()
    {
        _leverSound.Play();
        yield return PullLever(0, 1);

        _rattleSound.volume = 0;
        _rattleSound.Play();
        for (var time = 0f; time < FallDuration; time += Time.deltaTime)
        {
            _speed = Mathf.Min(FastestFall, _speed + Gravity * Time.deltaTime);
            Run(_speed);
            yield return null;
        }

        _rattleSound.Stop();
        _speed = 0;
        _tremble = 1;
        _jerkSound.Play();
        PlayerRig.Vibrate(JerkStrength, JerkDuration);
        yield return new WaitForSeconds(WonderTime);

        yield return Say("Empty");

        _leverSound.Play();
        yield return PullLever(1, 0);

        _motorSound.volume = 0;
        _motorSound.Play();
        // Nobody sees how much of it is really out
        _out = Mathf.Min(_out, FastestRise * RiseDuration * .8f);
        var from = _out;
        for (var time = 0f; time < RiseDuration; time += Time.deltaTime)
        {
            var passed = time / RiseDuration;
            var left = from * (1 - Mathf.SmoothStep(0, 1, passed));
            _motorSound.volume = _hum * Mathf.Clamp01(Mathf.Min(passed, 1 - passed) * 6);
            Run((left - _out) / Mathf.Max(Time.deltaTime, .001f));
            if (_steaming <= 0 && _out < SteamsFrom)
                Steam();
            yield return null;
        }

        _motorSound.Stop();
        (_out, _speed) = (0, 0);
        ShowChain();
        _jerkSound.PlayOneShot(_jerkSound.clip, .35f);
    }

    public override void Restore()
    {
        base.Restore();
        foreach (var sound in new[] { _rattleSound, _motorSound, _steamSound })
            sound.Stop();
        _steam.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        (_out, _speed, _tremble, _steaming) = (0, 0, 0, 0);
        _lever.localRotation = _leverUp;
        ShowChain();
    }

    private IEnumerator PullLever(float from, float to)
    {
        for (var time = 0f; time < LeverDuration; time += Time.deltaTime)
        {
            Pull(Mathf.SmoothStep(from, to, time / LeverDuration));
            yield return null;
        }

        Pull(to);
        void Pull(float part) => _lever.localRotation = _leverUp * Quaternion.Euler(-LeverAngle * part, 0, 0);
    }

    /// <param name="speed">In metres per second, down is more than 0</param>
    private void Run(float speed)
    {
        _out += speed * Time.deltaTime;
        ShowChain();
        var strength = Mathf.Clamp01(Mathf.Abs(speed) / FastestFall);
        _rattleSound.volume = _rattle * strength;
        _rattleSound.pitch = Mathf.Lerp(.75f, 1.2f, strength);
        if (Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(RattleBuzz * strength, BuzzInterval * .6f);
    }

    private void Steam()
    {
        _steaming = SteamDuration;
        _steam.Play();
        _steamSound.Play();
    }

    private void ShowChain()
    {
        _drum.localRotation = _drumStart * Quaternion.Euler(_out / _drumRadius * Mathf.Rad2Deg % 360, 0, 0);
        _wheel.localRotation = _wheelStart * Quaternion.Euler(_out / _wheelRadius * Mathf.Rad2Deg % 360, 0, 0);
        var reach = SwingReach * Mathf.Lerp(1, FallingSwing, _out / 5);
        var swing = new Vector3(Mathf.Sin(_sway) * reach, Tremble * _tremble * Mathf.Sin(Time.time * TrembleSpeed), Mathf.Sin(_sway * .83f + 1) * reach * .6f);
        // Every link moves on until the next one is in its place, so there seems to be no end to them
        _look.SetFloat(Phase, Mathf.Repeat(_out, _link));
        _look.SetFloat(End, _overWheel + _shortest + _out);
        _look.SetVector(Swing, swing);
        _chain.SetPropertyBlock(_look);

        var hangs = _shortest + _out;
        _anchor.gameObject.SetActive(_out < Deepest);
        _anchor.localPosition = _anchorPlace + Vector3.down * _out + new Vector3(swing.x * hangs, swing.y, swing.z * hangs);
        _anchor.localRotation = Quaternion.Euler(-swing.z * Mathf.Rad2Deg, 0, swing.x * Mathf.Rad2Deg);
    }

    protected override void Update()
    {
        base.Update();
        _tremble = Mathf.MoveTowards(_tremble, 0, _tremble * TrembleFade * Time.deltaTime + .001f);
        _sway += SwingSpeed / Mathf.Sqrt(1 + _out * .4f) * Time.deltaTime;
        ShowChain();
        if (_steaming <= 0)
            return;

        _steaming -= Time.deltaTime;
        if (_steaming <= 0)
            _steam.Stop();
    }
}
