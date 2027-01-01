using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Triton, the coldest place of the journey. The player lays a warm hand on the ice. It cracks, the crack runs away past the deck, everything is silent, and then
/// a dark geyser blows up out of the ground, kilometres high. What comes down again is black snow, on a robot that was just clean.
/// </summary>
public class GeyserView : SightView
{
    // The last part of the names of the lines
    private const string CrackMoment = "Crack";
    private const string UnderMoment = "Under";
    private const string BlowMoment = "Blow";
    private const string BlackMoment = "Black";

    // Of a hand on the ice, in seconds and metres
    private const float WarmFor = 2.5f;
    private const float WarmAgainFor = 1.2f;
    private const float FreezesIn = 9;
    private const float CoolsIn = 1.4f;
    private const float HandReach = .24f;
    private const float MeltedSize = .125f;
    private const float HandAside = .07f;
    /// <summary>A hand that stays there is as clear as pointing at it.</summary>
    private const float TouchingTime = .25f;
    /// <summary>For who does nothing. Then the robot does it.</summary>
    private const float Patience = 14;
    private const float RobotFlies = 1.5f;

    // Of the crack, in seconds
    private const float BreaksIn = .18f;
    private const float SaysItAfter = .7f;
    private const float RunsAfter = .8f;
    private const float RunsFor = 6.4f;
    private const float RumbleStops = .3f;
    private const float Silence = 1.7f;
    private const float LongestWaitForLook = 5;
    private const float LooksAhead = 42;
    /// <summary>Ice doesn't tear evenly: it holds, and then it gives way.</summary>
    private const int Jerks = 6;
    private const float Hold = .62f;
    /// <summary>Close by it goes slowly, and further away faster and faster.</summary>
    private const float GoesFaster = 2.1f;
    /// <summary>From the player, in metres: from there it is loud enough to hear where it goes.</summary>
    private const float FarthestSound = 7;

    // Of the geysers, in seconds after the first one blew up
    /// <summary>The same number as in DarkGeysers.shader.</summary>
    private const int MostGeysers = 8;
    private static readonly float[] OthersBlow = { 5.2f, 7.4f, 9.6f };
    private const float HighAfter = 4.3f;
    private const float SnowFrom = 4.5f;
    private const float BlackFrom = 8;
    private const float BlackAfter = 11;
    private const float SnowsUntil = 34;
    private const float HissSwells = 3;
    private const float NextBlowsAfter = 1.6f;
    private const float WondersFor = 3;

    /// <summary>From 0 to 1: on everything that is turned up.</summary>
    private const float DustOnRobot = .62f;
    private const float ShakesOffAfter = .4f;
    private const float Startled = 1.2f;

    private const float BuzzInterval = .09f;
    private const float WarmBuzz = .16f;
    private const float RunBuzz = .5f;

    private static readonly int Hand = Shader.PropertyToID("_Hand");
    private static readonly int Warmth = Shader.PropertyToID("_Warmth");
    private static readonly int Crack = Shader.PropertyToID("_Crack");
    private static readonly int Reach = Shader.PropertyToID("_Reach");
    private static readonly int Geysers = Shader.PropertyToID("_Geysers");

    [SerializeField, Tooltip("The clear ice beside the deck")]
    private Renderer _ice;

    [SerializeField, Tooltip("Where a hand lies on it. Y points out of the ice")]
    private Transform _top;

    [SerializeField, Tooltip("Where the robot lays its own hand")]
    private Transform _handle;

    [SerializeField, Tooltip("Ice that turns to gas under a warm hand")]
    private ParticleSystem _vapour;

    [SerializeField, Tooltip("The crack in the ground")]
    private Renderer _crack;

    [SerializeField, Tooltip("Where it goes, from the ice to the geyser. As children of the parent of the crack")]
    private Vector3[] _path;

    [SerializeField, Tooltip("All geysers together")]
    private Renderer _geysers;

    [SerializeField, Tooltip("How many there are")]
    private int _count = 4;

    [SerializeField, Tooltip("Something to look at: the top of the nearest geyser")]
    private Transform _high;

    [SerializeField]
    private ParticleSystem _blackSnow;

    [SerializeField, Tooltip("Dust that the robot shakes off")]
    private ParticleSystem _puff;

    [SerializeField, Tooltip("Dust that the blow throws over the ground")]
    private LandingDustView _dust;

    [Header("Sounds")]
    [SerializeField]
    private AudioSource _warmSound;

    [SerializeField]
    private AudioSource _crackSound;

    [SerializeField, Tooltip("Runs along with the crack")]
    private AudioSource _runSound;

    [SerializeField]
    private AudioSource _rumbleSound;

    [SerializeField]
    private AudioSource _boomSound;

    [SerializeField]
    private AudioSource _roarSound;

    [SerializeField, Tooltip("Goes on for as long as they blow")]
    private AudioSource _hissSound;

    [SerializeField]
    private AudioSource _shakeSound;

    private readonly Vector4[] _ages = new Vector4[MostGeysers];
    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private DeckLightView _lanterns;
    private MaterialPropertyBlock _look;
    private HandMotion[] _hands;
    private Vector3 _touched;
    private float[] _lengths;
    private float _rumbleVolume;
    private float _hissVolume;
    private float _melted;
    private float _warmth;
    private float _cracked;
    private float _reach;
    private float _sinceBlow = -1;
    private float _buzzAt;
    private float _waited;
    private float _touching;
    private bool _isDocked;
    private bool _isWarming;
    private bool _isBroken;
    private bool _isBusy;
    private bool _hasRobotHand;
    private bool _isMet;

    public override bool IsFinished => _isMet;
    protected override bool KeepsHandsBusy => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _lanterns = GetComponentInParent<DeckLightView>();
        _look = new MaterialPropertyBlock();
        _hands = new[] { new HandMotion(InteractorHandedness.Left), new HandMotion(InteractorHandedness.Right) };
        (_rumbleVolume, _hissVolume) = (_rumbleSound.volume, _hissSound.volume);
        MeasurePath();
        Quiet();
        _landmarkModel.OnDocked += Arrive;
        _landmarkModel.OnSetSail += PackUp;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnDocked -= Arrive;
        _landmarkModel.OnSetSail -= PackUp;
        // When the whole game closes, the robot may be gone already
        if (gameObject.scene.isLoaded)
            CalmRobot();
    }

    private void Arrive() => (_isDocked, _waited) = (_landmarkModel.Current == Stop.Landmark, 0);

    /// <summary>The deck sails away, and the robot comes along.</summary>
    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        HushMusic(false);
        CalmRobot();
    }

    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        _isMet = false;
        Quiet();
        CalmRobot();
    }

    /// <summary>Everything as the player found it: whole ice, and nothing that blows.</summary>
    private void Quiet()
    {
        (_isWarming, _isBroken, _isBusy) = (false, false, false);
        (_melted, _warmth, _cracked, _reach, _sinceBlow) = (0, 0, 0, 0, -1);
        for (var i = 0; i < MostGeysers; i++)
            _ages[i] = new Vector4(-1, -1);
        foreach (var sound in new[] { _warmSound, _runSound, _rumbleSound, _roarSound, _hissSound })
            sound.Stop();
        _blackSnow.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        SetVapour(false);
        ShowAll();
    }

    /// <summary>Clean, and at its own place. Also when this place goes away.</summary>
    private void CalmRobot()
    {
        TakeHandAway();
        _botController.CoverWithSnow(0, true);
        _botController.LookAt(null);
    }

    // --- The story ---

    public override IEnumerator Show()
    {
        _isBusy = true;
        yield return WarmIce(_isMet ? WarmAgainFor : WarmFor);
        Break();
        if (_isMet)
            yield return BlowHarder();
        else
            yield return Meet();
        _isBusy = false;
    }

    /// <summary>The ice is so cold that a hand is enough to make gas out of it.</summary>
    private IEnumerator WarmIce(float duration)
    {
        _isWarming = true;
        _touched = _top.position;
        _warmSound.Play();
        SetVapour(true);
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            _melted = Mathf.Max(_melted, Mathf.SmoothStep(0, 1, time / duration));
            _warmth = Mathf.MoveTowards(_warmth, 1, Time.deltaTime / duration);
            FollowHand();
            Buzz(WarmBuzz * _warmth);
            yield return null;
        }

        _isWarming = false;
        _warmSound.Stop();
        SetVapour(false);
    }

    private void Break()
    {
        _isBroken = true;
        HushMusic(!_isMet);
        _crackSound.pitch = Random.Range(.92f, 1.08f);
        _crackSound.Play();
        PlayerRig.Vibrate(1, .12f);
        _lanterns.Shake();
        _botController.Bump(Startled);
        TakeHandAway();
    }

    private IEnumerator Meet()
    {
        _botController.LookAt(_top);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        yield return new WaitForSeconds(SaysItAfter);
        yield return Say(CrackMoment);
        yield return new WaitForSeconds(RunsAfter);
        yield return RunAway();

        // Nothing at all. That is the worst of it
        yield return new WaitForSeconds(Silence);
        yield return WaitForLook();
        Blow();
        yield return new WaitForSeconds(HighAfter);
        yield return Say(BlowMoment);
        HushMusic(false);
        yield return new WaitUntil(() => _sinceBlow > BlackAfter && !IsReading);
        yield return Say(BlackMoment);
        yield return ShakeOff();
        _isMet = true;
    }

    /// <summary>The crack goes from the ice past the deck, and then away over the plain.</summary>
    private IEnumerator RunAway()
    {
        _rumbleSound.volume = 0;
        _rumbleSound.Play();
        _runSound.Play();
        _botController.LookAt(_runSound.transform);
        var hasSaidIt = false;
        for (var time = 0f; time < RunsFor; time += Time.deltaTime)
        {
            var passed = time / RunsFor;
            _reach = _lengths[^1] * Mathf.Pow(InJerks(passed), GoesFaster);
            _runSound.transform.localPosition = NearPlayer(PlaceOnPath(_reach));
            _rumbleSound.volume = _rumbleVolume * Mathf.Sqrt(passed);
            Buzz(RunBuzz * passed);
            if (!hasSaidIt && passed > .22f && CanTalk)
            {
                Remark(UnderMoment);
                hasSaidIt = true;
            }

            yield return null;
        }

        _reach = _lengths[^1];
        _runSound.Stop();
        for (var time = 0f; time < RumbleStops; time += Time.deltaTime)
        {
            _rumbleSound.volume = _rumbleVolume * (1 - time / RumbleStops);
            yield return null;
        }

        _rumbleSound.Stop();
        yield return new WaitUntil(() => !DialogController.IsTalking);
    }

    private void Blow()
    {
        (_ages[0], _sinceBlow) = (new Vector4(0, 0), 0);
        _boomSound.Play();
        _roarSound.Play();
        _hissSound.volume = 0;
        _hissSound.Play();
        PlayerRig.Vibrate(1, .7f);
        _dust.Blow();
        _lanterns.Shake();
        _botController.LookAt(_high);
        _botController.Bump(Startled);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
    }

    /// <summary>The player does it again: another blast, and another geyser far away for as long as there are any left.</summary>
    private IEnumerator BlowHarder()
    {
        yield return new WaitForSeconds(Silence / 2);
        _ages[0].y = 0;
        _boomSound.Play();
        PlayerRig.Vibrate(.8f, .5f);
        _lanterns.Shake();
        yield return new WaitForSeconds(NextBlowsAfter);
        for (var i = 1; i < _count; i++)
        {
            if (_ages[i].x >= 0)
                continue;

            _ages[i] = Vector4.zero;
            break;
        }

        yield return new WaitForSeconds(WondersFor);
    }

    private IEnumerator ShakeOff()
    {
        _botController.Move(BotAnimation.Do_Spin);
        yield return new WaitForSeconds(ShakesOffAfter);
        _puff.transform.position = _botModel.Backpack.position;
        _puff.Play();
        _shakeSound.Play();
        _botController.CoverWithSnow(0, true);
        _botController.LookAt(null);
    }

    /// <summary>What happens there is too good to miss. For who keeps looking somewhere else it happens anyway.</summary>
    private IEnumerator WaitForLook()
    {
        for (var waited = 0f; waited < LongestWaitForLook && (IsReading || Vector3.Angle(PlayerRig.FlatForward, PlayerRig.FlatDirectionTo(_high.position)) > LooksAhead); waited += IsReading ? 0 : Time.deltaTime)
            yield return null;
    }

    public override void Illustrate(string moment)
    {
        if (moment == FirstMoment && _sinceBlow >= 0)
            _ages[0].y = 0;
    }

    // --- In every frame ---

    protected override void Update()
    {
        base.Update();
        if (_isBusy)
            _guideController.GiveTime();
        if (_isDocked && !_isBusy)
            WaitForHand();

        if (!_isWarming)
        {
            _melted = Mathf.MoveTowards(_melted, 0, Time.deltaTime / FreezesIn);
            _warmth = Mathf.MoveTowards(_warmth, 0, Time.deltaTime / CoolsIn);
        }

        _cracked = Mathf.MoveTowards(_cracked, _isBroken ? 1 : 0, Time.deltaTime / BreaksIn);
        if (_sinceBlow >= 0)
            KeepBlowing();
        ShowAll();
    }

    private void KeepBlowing()
    {
        var before = _sinceBlow;
        _sinceBlow += Time.deltaTime;
        for (var i = 0; i < MostGeysers; i++)
        {
            _ages[i].x += _ages[i].x >= 0 ? Time.deltaTime : 0;
            _ages[i].y += _ages[i].y >= 0 ? Time.deltaTime : 0;
        }

        for (var i = 0; i < OthersBlow.Length; i++)
        {
            if (before < OthersBlow[i] && _sinceBlow >= OthersBlow[i])
                _ages[i + 1] = Vector4.zero;
        }

        _hissSound.volume = _hissVolume * Mathf.Clamp01(_sinceBlow / HissSwells);
        if (before < SnowFrom && _sinceBlow >= SnowFrom)
            _blackSnow.Play();
        if (before < SnowsUntil && _sinceBlow >= SnowsUntil)
            _blackSnow.Stop();
        if (!_isMet && _isDocked && _sinceBlow is > BlackFrom and < BlackAfter)
            _botController.CoverWithSnow(DustOnRobot * Mathf.InverseLerp(BlackFrom, BlackAfter, _sinceBlow), true);
    }

    private void ShowAll()
    {
        _ice.GetPropertyBlock(_look);
        _look.SetVector(Hand, new Vector4(_touched.x, _touched.y, _touched.z, MeltedSize * Mathf.Sqrt(_melted)));
        _look.SetFloat(Warmth, _warmth);
        _look.SetFloat(Crack, _cracked);
        _ice.SetPropertyBlock(_look);

        _crack.enabled = _reach > 0;
        _look.Clear();
        _look.SetFloat(Reach, _reach);
        _crack.SetPropertyBlock(_look);

        _geysers.enabled = _sinceBlow >= 0;
        _look.Clear();
        _look.SetVectorArray(Geysers, _ages);
        _geysers.SetPropertyBlock(_look);
        _look.Clear();
    }

    // --- The hand on the ice ---

    /// <summary>The spot stays under the hand. Who points at it from further away warms the middle.</summary>
    private void FollowHand()
    {
        var goal = _top.TransformPoint(Vector3.ClampMagnitude(TouchedPlace() ?? Vector3.zero, HandAside));
        _touched = _melted < .05f ? goal : Vector3.Lerp(_touched, goal, Smoothing.Step(3));
    }

    /// <summary>Where a hand lies on the ice, seen from the middle of it.</summary>
    private Vector3? TouchedPlace()
    {
        Vector3? touched = null;
        foreach (var hand in _hands)
        {
            hand.Read();
            var place = hand.IsSeen ? _top.InverseTransformPoint(hand.Palm.position) : Vector3.one;
            if (place.magnitude < HandReach)
                touched = new Vector3(place.x, 0, place.z);
        }

        return touched;
    }

    /// <summary>Nobody touches the ice. Then the robot shows how.</summary>
    private void WaitForHand()
    {
        var button = ButtonOf(0);
        if (!button.IsOffered || IsReading)
            return;

        // The first time it is their turn until something happens
        if (!_isMet)
            _guideController.GiveTime();
        _touching = TouchedPlace().HasValue ? _touching + Time.deltaTime : 0;
        if (_touching > TouchingTime)
        {
            button.Choose();
            return;
        }

        _waited += button.Progress > 0 || _touching > 0 || DialogController.IsTalking ? 0 : Time.deltaTime;
        if (_waited < Patience || _isMet)
            return;

        _waited = 0;
        StartCoroutine(LayRobotHand());
    }

    private IEnumerator LayRobotHand()
    {
        _hasRobotHand = true;
        _botController.Bring(_handle, BotHand.Right);
        yield return new WaitForSeconds(RobotFlies);
        if (ButtonOf(0).IsOffered)
            ButtonOf(0).Choose();
        else if (!_isBusy)
            TakeHandAway();
    }

    private void TakeHandAway()
    {
        if (!_hasRobotHand)
            return;

        _hasRobotHand = false;
        _botController.PutAway(_handle);
    }

    private void SetVapour(bool isOn)
    {
        var emission = _vapour.emission;
        emission.enabled = isOn;
    }

    private void Buzz(float strength)
    {
        if (Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(strength, BuzzInterval * .6f);
    }

    // --- The way of the crack ---

    private void MeasurePath()
    {
        _lengths = new float[_path.Length];
        for (var i = 1; i < _path.Length; i++)
            _lengths[i] = _lengths[i - 1] + Vector3.Distance(_path[i - 1], _path[i]);
    }

    private Vector3 PlaceOnPath(float metres)
    {
        var i = 1;
        while (i < _path.Length - 1 && _lengths[i] < metres)
            i++;
        return Vector3.Lerp(_path[i - 1], _path[i], Mathf.InverseLerp(_lengths[i - 1], _lengths[i], metres));
    }

    private static Vector3 NearPlayer(Vector3 place) => Vector3.ClampMagnitude(place, FarthestSound);

    private static float InJerks(float passed)
    {
        var jerk = Mathf.Floor(passed * Jerks);
        var inside = passed * Jerks - jerk;
        var given = Mathf.Lerp(inside * (1 - Hold), 1, Mathf.SmoothStep(0, 1, (inside - .35f) / .4f));
        return Mathf.Min(1, (jerk + given) / Jerks);
    }
}
