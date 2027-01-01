using System.Collections;
using UnityEngine;

/// <summary>
/// The fastest wind of all, between the clouds of Neptune. The robot only wants to measure it, and a moment later it hangs in the wind like a kite. The
/// player pulls it in on its rope, hand over hand.
/// </summary>
public class KiteRobotView : SightView
{
    // The last part of the names of the lines
    private const string BlownMoment = "Blown";
    private const string PullMoment = "Pull";
    private const string GustMoment = "Gust";
    private const string CloseMoment = "Close";
    private const string SafeMoment = "Safe";

    // In seconds
    /// <summary>After the deck has arrived. By then the robot has said that nothing can go wrong.</summary>
    private const float MeasuresFor = 4.6f;
    private const float QuietBefore = .5f;
    private const float CupsAhead = .45f;
    private const float FliesOffIn = 1.5f;
    /// <summary>The sound of it goes on much longer, and then nobody hears what the robot shouts.</summary>
    private const float WhooshEndsAt = 2.3f;
    private const float LandsIn = 1.15f;
    /// <summary>Who does nothing sees how it goes.</summary>
    private const float Patience = 14;
    private const float PatienceAfterPointing = 2.2f;
    private const float PatienceAfterPulling = 8;
    private const float BetweenOwnPulls = 1.5f;
    private static readonly Vector2 BetweenGusts = new(4.2f, 6.5f);
    private const float GustDuration = 1.7f;
    private const float GustRise = .35f;

    // Along the rope, in metres
    private const float Longest = 4.4f;
    private const float Close = 2.2f;
    private const float Nearest = 1.05f;
    private const float Gain = 1.4f;
    /// <summary>For somebody who only squeezes, or who points at it.</summary>
    private const float OwnPull = .7f;
    private const float OwnPullSpeed = 1.4f;
    /// <summary>A gust takes it back a bit when nobody holds the rope.</summary>
    private const float SlipSpeed = .6f;
    private const float PulledEnough = .9f;
    /// <summary>Around its waist, in front of its backpack.</summary>
    private static readonly Vector3 Middle = new(0, -.030f, .047f);

    // How it hangs there, in degrees and per second
    private const float Climbs = 15;
    private const float LeansForward = 34;
    private const float SwaysAside = 13;
    private const float SwaysUp = 6;
    private const float Rolls = 20;
    private const float WilderInGust = 1.1f;
    private const float Tumbles = 400;
    private const float FlailsEvery = 3.4f;

    private const float LouderInGust = .8f;

    private const float RopeBuzz = .10f;
    private const float GustBuzz = .45f;

    [SerializeField]
    private KiteRopeView _rope;

    [SerializeField]
    private WindMeterView _meter;

    [SerializeField, Tooltip("Everything that the wind takes along")]
    private WindRagsView _rags;

    [SerializeField, Tooltip("The roar of the wind")]
    private BackgroundSoundView _roar;

    [SerializeField]
    private AudioSource _gustSound;

    [SerializeField, Tooltip("The robot goes")]
    private AudioSource _whooshSound;

    [SerializeField, Tooltip("The robot is back on the deck")]
    private AudioSource _landSound;

    private readonly Spring _stretch = new(9, .35f);
    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    /// <summary>What it looks at. It believes that it is still at its own place, so that is not where the player is.</summary>
    private Transform _face;
    private Vector3 _home;
    private Phase _phase;
    private float _time;
    private float _sinceDocked;
    private float _quiet;
    private float _length;
    private float _ownPull;
    private float _pulled;
    private float _sincePulled;
    private float _sinceOut;
    private float _untilGust;
    private float _gustTime = GustDuration;
    private float _sinceFlail;
    private float _whooshVolume;
    private bool _isDocked;
    private bool _wasOut;
    private bool _isSaved;
    private bool _saidPull;
    private bool _saidGust;
    private bool _saidClose;

    private enum Phase { OnDeck, FliesOff, Hangs, Lands }

    public override bool IsFinished => _isSaved;
    protected override bool KeepsHandsBusy => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _face = new GameObject("Face").transform;
        _face.SetParent(transform, false);
        _rope.Gain = Gain;
        _whooshVolume = _whooshSound.volume;
        _landmarkModel.OnDocked += Arrive;
        _landmarkModel.OnSetSail += PackUp;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnDocked -= Arrive;
        _landmarkModel.OnSetSail -= PackUp;
        PlayerRig.IsWorldMoving = false;
        // When the whole game closes, the robot may be gone already
        if (gameObject.scene.isLoaded)
            Calm();
    }

    private void Arrive()
    {
        (_isDocked, _sinceDocked) = (_landmarkModel.Current == Stop.Landmark, 0);
        PlayerRig.IsWorldMoving = _isDocked;
    }

    /// <summary>The deck sails away, and the robot comes along.</summary>
    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        PlayerRig.IsWorldMoving = false;
        _rope.Untie();
        Calm();
    }

    protected override bool CanChoose(int choice) => _phase == Phase.Hangs || _phase == Phase.OnDeck && _isSaved;

    public override IEnumerator Show()
    {
        // They want to do it once more
        if (_phase == Phase.OnDeck)
            FlyOff();
        yield return new WaitUntil(() => _phase == Phase.Hangs);

        _sincePulled = _pulled > 0 ? 0 : Mathf.Min(_sincePulled, PatienceAfterPulling - PatienceAfterPointing);
        yield return new WaitUntil(() => _phase == Phase.OnDeck);

        _botController.Move(BotAnimation.Do_Giggle);
        if (_isSaved)
            yield break;

        yield return Say(SafeMoment);
        _isSaved = true;
    }

    public override void Restore()
    {
        base.Restore();
        Calm();
        _meter.Restore();
        (_wasOut, _isSaved, _saidPull, _saidGust, _saidClose) = (false, false, false, false, false);
        (_pulled, _sinceDocked) = (0, 0);
    }

    /// <summary>It is at its own place at once, and hangs still.</summary>
    private void Calm()
    {
        _phase = Phase.OnDeck;
        HushMusic(false);
        _botController.Jump(Vector3.zero);
        _botController.Lean(Quaternion.identity);
        _botController.SwitchMotor(true);
        _botController.LookAt(null);
    }

    protected override void Update()
    {
        base.Update();
        _sinceDocked += Time.deltaTime;
        _quiet = CanTalk ? _quiet + Time.deltaTime : 0;
        Blow();
        if (!_isDocked)
            return;

        if (_phase == Phase.OnDeck && !_wasOut)
            Measure();
        _rope.Read(!IsReading);
        _rope.Wind = _phase == Phase.OnDeck ? .12f : .55f + .45f * GustStrength;
        _time += Time.deltaTime;
        if (_phase == Phase.Hangs)
        {
            Pull();
            Remind();
        }

        if (_phase != Phase.OnDeck)
            Hang();
    }

    // --- The wind ---

    private float GustStrength => _gustTime < GustDuration ? Smoothing.Push(_gustTime / GustDuration, GustRise) : 0;

    private void Blow()
    {
        _gustTime += Time.deltaTime;
        _untilGust -= Time.deltaTime;
        if (_phase == Phase.Hangs && _untilGust < 0 && !IsReading)
            StartGust();

        var gust = GustStrength;
        _rags.Gust = gust;
        _rags.IsBlowing = _isDocked && _sinceDocked > LandmarkModel.CloudsOpeningTime;
        _roar.Strength = 1 + LouderInGust * gust;
    }

    private void StartGust()
    {
        _untilGust = Random.Range(BetweenGusts.x, BetweenGusts.y);
        _gustTime = 0;
        _gustSound.pitch = Random.Range(.85f, 1.05f);
        _gustSound.Play();
    }

    // --- The robot ---

    /// <summary>It ties the rope around itself, and says that nothing can go wrong. Then it goes.</summary>
    private void Measure()
    {
        if (!_rope.IsTied)
        {
            _rope.Tie(_botModel.Backpack, Middle);
            _rope.Slack = 1;
        }

        if (_sinceDocked < MeasuresFor - CupsAhead || _quiet < QuietBefore - CupsAhead || !_guideController.TryDropQuestion())
            return;

        _meter.Break();
        if (_sinceDocked > MeasuresFor && _quiet > QuietBefore)
            FlyOff();
    }

    private void FlyOff()
    {
        _wasOut = true;
        (_phase, _time, _length, _sinceOut) = (Phase.FliesOff, 0, Longest, 0);
        (_pulled, _ownPull, _sincePulled, _untilGust) = (0, 0, 0, BetweenGusts.y);
        _home = _botModel.Backpack.position - _botModel.Jumped;
        _botController.SwitchMotor(false);
        _botController.LookAt(_face);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        _whooshSound.Play();
        PlayerRig.Vibrate(GustBuzz, .3f);
        if (_isSaved)
            return;

        HushMusic(true);
        Remark(BlownMoment);
    }

    /// <summary>Where it is at the end of so much rope.</summary>
    private Vector3 InTheWind(float length)
    {
        var wild = 1 + WilderInGust * GustStrength;
        var time = Time.time;
        var aside = SwaysAside * wild * (.7f * Mathf.Sin(time * .83f) + .3f * Mathf.Sin(time * 2.3f + 1));
        // Close to the deck it goes higher, to come over the rail
        var up = Climbs + 26 * Mathf.InverseLerp(Close, Nearest, length) + SwaysUp * wild * (.7f * Mathf.Sin(time * 1.21f + 2) + .3f * Mathf.Sin(time * 3.1f));
        return _rope.Ring + Quaternion.Euler(-up, aside, 0) * Vector3.forward * (length + _stretch.Value.x);
    }

    private void Hang()
    {
        _stretch.Move(Vector3.zero, Time.deltaTime);
        _sinceOut += Time.deltaTime;
        _whooshSound.volume = _whooshVolume * Mathf.InverseLerp(WhooshEndsAt, FliesOffIn, _sinceOut);
        var inWind = InTheWind(_length);
        var (away, tumble) = (1f, 0f);
        if (_phase == Phase.FliesOff)
        {
            var part = Mathf.Clamp01(_time / FliesOffIn);
            away = Mathf.Pow(part, 1.9f);
            tumble = Tumbles * (1 - part) * Mathf.Sin(part * Mathf.PI);
            if (part >= 1)
            {
                // The rope gets tight with a jerk
                _phase = Phase.Hangs;
                _stretch.Push(Vector3.right * 5);
                PlayerRig.Vibrate(GustBuzz, .12f);
            }
        }
        else if (_phase == Phase.Lands)
        {
            var part = Mathf.Clamp01(_time / LandsIn);
            away = 1 - Mathf.SmoothStep(0, 1, part);
            if (part >= 1)
            {
                _landSound.Play();
                _rope.Slack = 1;
                Calm();
                return;
            }
        }

        var place = Vector3.Lerp(_home, inWind, away) + Vector3.up * (.28f * Mathf.Sin(away * Mathf.PI));
        _rope.Slack = Mathf.Clamp01(1 - 2.5f * away);
        _botController.Jump(place - _home);

        var toEyes = PlayerRig.Camera.transform.position - place;
        _face.position = _home + toEyes;
        var flat = Vector3.ProjectOnPlane(toEyes, Vector3.up).normalized;
        var wild = 1 + WilderInGust * GustStrength;
        var roll = Rolls * wild * (.75f * Mathf.Sin(Time.time * 1.07f + 1) + .25f * Mathf.Sin(Time.time * 3.7f)) + 2.5f * Mathf.Sin(Time.time * 31);
        _botController.Lean(Quaternion.AngleAxis(roll * away + tumble, flat) * Quaternion.AngleAxis(LeansForward * away, Vector3.Cross(Vector3.up, flat)));

        _sinceFlail += Time.deltaTime;
        if (_phase == Phase.Hangs && _sinceFlail > FlailsEvery)
        {
            _sinceFlail = 0;
            _botController.Move(BotAnimation.Do_Shock_And_Awe);
        }
    }

    // --- The rope ---

    private void Pull()
    {
        _guideController.GiveTime();
        _sincePulled += Time.deltaTime;
        if (_rope.Pulled > 0 || _rope.IsHeld)
        {
            _sincePulled = 0;
            ButtonOf(0).Choose();
        }
        else if (_rope.WasMissed && _sinceOut > 1)
        {
            // A squeeze counts too, for somebody who can't reach the rope
            _sincePulled = 0;
            _ownPull += OwnPull;
            ButtonOf(0).Choose();
        }

        var isShown = IsSeen && !ButtonOf(0).IsOffered;
        if (isShown && _sincePulled > PatienceAfterPulling)
        {
            _sincePulled -= BetweenOwnPulls;
            _ownPull += OwnPull;
        }
        else if (!isShown && _sinceOut > Patience)
        {
            ButtonOf(0).Choose();
        }

        var own = Mathf.Min(_ownPull, OwnPullSpeed * Time.deltaTime);
        _ownPull -= own;
        var pulled = _rope.Pulled * Gain + own;
        _pulled += pulled;
        _length -= pulled;
        var gust = GustStrength;
        if (!_rope.IsHeld && own <= 0)
            _length = Mathf.Min(Longest, _length + SlipSpeed * gust * Time.deltaTime);
        _rope.Vibrate(RopeBuzz + GustBuzz * gust, .04f);
        if (_length > Nearest)
            return;

        (_phase, _time, _length) = (Phase.Lands, 0, Nearest);
    }

    /// <summary>What it shouts from out there, each of it once.</summary>
    private void Remind()
    {
        if (_isSaved || !CanTalk)
            return;

        if (!_saidPull)
        {
            _saidPull = true;
            Remark(PullMoment);
        }
        else if (!_saidClose && _length < Close)
        {
            _saidClose = true;
            Remark(CloseMoment);
        }
        else if (!_saidGust && !_saidClose && _pulled > PulledEnough)
        {
            // Just when it goes well
            _saidGust = true;
            StartGust();
            Remark(GustMoment);
        }
    }
}
