using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Iapetus, a moon that is half black and half white. The player takes a tin of black dust and sprinkles it on the white ice. The black spot gets warm in the
/// Sun and starts to grow, and that is how half of the moon became black.
/// </summary>
public class BlackDustView : SightView
{
    // The last part of the names of the lines
    private const string WarmMoment = "Warm";

    // Of the dust, in metres and seconds
    private const float Gravity = .223f;
    private const float FallTime = 1.7f;
    private const float Scatter = .17f;
    /// <summary>Grains per second, when the player holds the tin still and when they shake it.</summary>
    private const float SlowFlow = 9;
    private const float FastFlow = 42;
    private const float StillHand = .2f;
    private const float ShakingHand = 1.3f;

    // The hand of the player. A bit to the side is a lot to the side for the dust
    private const float HandGain = 3.2f;
    private const float UsualReach = .42f;
    private const float MostAside = .85f;
    private const float MostAhead = .75f;

    // Of the tin, in metres
    private const float Height = .102f;
    private const float AbovePalm = .034f;
    /// <summary>From 0 to 1: how much it goes along with a hand that tilts.</summary>
    private const float ShareOfHand = .25f;
    /// <summary>From 0 to 1: how much the holes are below instead of ahead.</summary>
    private const float UpsideDown = .42f;

    /// <summary>Grains on the ice. After this many it is black enough to get warm.</summary>
    private const int Enough = 75;
    // In seconds
    private const float SaysItAfter = 1.6f;
    private const float SprinkleLonger = 7;
    private const float ShakePause = .24f;
    private const float PointingTime = 6;

    /// <summary>Of the vapour, per second: always a bit, and a lot while the robot tells about it.</summary>
    private const float LittleVapour = 5;
    private const float MuchVapour = 26;
    private const float MuchVapourTime = 9;

    private const float TakeVibration = .25f;
    private const float ShakeVibration = .2f;
    private const float VibrationDuration = .03f;

    [SerializeField, Tooltip("What the player holds. Its holes are on top")]
    private Transform _tin;

    [SerializeField, Tooltip("Around the tin")]
    private PropGlow _glow;

    [SerializeField]
    private WarmSpotView _spot;

    [SerializeField, Tooltip("The dust that falls out of the tin")]
    private ParticleSystem _grains;

    [SerializeField, Tooltip("The dust that falls here all the time")]
    private ParticleSystem _oldDust;

    [SerializeField, Tooltip("The moon where the dust comes from")]
    private Transform _phoebe;

    [SerializeField]
    private AudioSource _takeSound;

    [SerializeField]
    private AudioSource _shakeSound;

    [SerializeField]
    private AudioSource _warmSound;

    private readonly Queue<(float Time, Vector3 Place)> _falling = new();
    private BotController _botController;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private HandyThing _thing;
    private HandMotion _hand;
    private float _toCome;
    private float _sinceShake;
    private float _vapourFor;
    private int _landed;
    private bool _isWarm;

    protected override bool KeepsHandsBusy => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _thing = new HandyThing(_tin);
        _landmarkModel.OnSetSail += PackUp;
    }

    private void Start()
    {
        // It only gets larger, also when nobody is there
        var here = Stop.Landmark.Info;
        if (_landmarkModel.HasVisited(here) || App.Get<PassportModel>().HasSeen(here))
            _spot.Remember();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnSetSail -= PackUp;
    }

    public override IEnumerator Show()
    {
        Take();
        _landed = 0;
        while (_landed < Enough)
            yield return null;

        _warmSound.Play();
        _spot.IsGrowing = true;
        _isWarm = true;
        yield return new WaitForSeconds(SaysItAfter);
        yield return Say(WarmMoment);
        yield return new WaitForSeconds(SprinkleLonger);
        PutBack();
    }

    public override void Illustrate(string moment)
    {
        if (moment == FirstMoment)
        {
            _vapourFor = MuchVapourTime;
        }
        else if (moment == SecondMoment)
        {
            _oldDust.Play();
            _botController.PointAt(_phoebe, PointingTime);
        }
    }

    public override void Restore()
    {
        base.Restore();
        _hand = null;
        _falling.Clear();
        _thing.Rest();
        _isWarm = _spot.IsGrowing = false;
        _spot.Vapour = 0;
    }

    /// <summary>The deck sails away, and the tin stays on it.</summary>
    private void PackUp(LandmarkView destination) => PutBack();

    private void Take()
    {
        _hand = new HandMotion(ButtonOf(0).UsedBy);
        _hand.Read();
        _thing.Leave();
        _takeSound.Play();
        Vibrate(TakeVibration);
    }

    private void PutBack()
    {
        if (_hand == null)
            return;

        _hand = null;
        _thing.Leave();
    }

    protected override void Update()
    {
        base.Update();
        var button = ButtonOf(0);
        (_glow.IsWaiting, _glow.IsPointedAt) = (button.IsOffered, button.Progress > 0);
        _vapourFor -= Time.deltaTime;
        _spot.Vapour = _vapourFor > 0 ? MuchVapour : _isWarm ? LittleVapour : 0;
        while (_falling.TryPeek(out var grain) && grain.Time < Time.time)
        {
            _spot.Drop(_falling.Dequeue().Place);
            _landed++;
        }
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        if (_hand == null)
        {
            _thing.GoHome();
            return;
        }

        _hand.Read();
        // It hangs still next to the passport
        if (IsReading)
            return;

        var palm = _hand.Palm;
        var velocity = VelocityTo(FindGoal(palm.position), palm.position);
        // The holes are on the side where the dust goes
        var up = Vector3.Slerp(Vector3.Slerp(velocity.normalized, palm.forward, ShareOfHand), Vector3.down, UpsideDown);
        var turn = Quaternion.LookRotation(Vector3.Cross(Vector3.Cross(up, Vector3.up), up), up);
        _thing.Follow(new Pose(palm.position + palm.up * AbovePalm - up * (Height / 2), turn));
        // Somebody who sprinkles is not waiting for the robot
        _guideController.GiveTime();
        if (_thing.IsThere)
            Sprinkle(palm.position + palm.up * AbovePalm + up * (Height / 2));
    }

    private void Sprinkle(Vector3 lid)
    {
        var shake = Mathf.InverseLerp(StillHand, ShakingHand, _hand.Velocity.magnitude);
        for (_toCome += Mathf.Lerp(SlowFlow, FastFlow, shake) * Time.deltaTime; _toCome >= 1; _toCome--)
        {
            var aside = Random.insideUnitCircle * Scatter;
            var goal = _spot.OnGround(FindGoal(lid) + new Vector3(aside.x, 0, aside.y));
            var grain = new ParticleSystem.EmitParams { position = lid, velocity = VelocityTo(goal, lid), startLifetime = FallTime };
            _grains.Emit(grain, 1);
            _falling.Enqueue((Time.time + FallTime, goal));
        }

        _sinceShake += Time.deltaTime;
        if (shake < .3f || _sinceShake < ShakePause)
            return;

        _sinceShake = 0;
        _shakeSound.transform.position = lid;
        _shakeSound.pitch = Random.Range(.9f, 1.15f);
        _shakeSound.Play();
        Vibrate(ShakeVibration);
    }

    /// <summary>Where the dust lands. That goes along with the hand, and it is always on the white ice.</summary>
    private Vector3 FindGoal(Vector3 hand)
    {
        var eyes = PlayerRig.Camera.transform.position;
        var ahead = Vector3.ProjectOnPlane(_spot.Middle - eyes, Vector3.up).normalized;
        var right = Vector3.Cross(Vector3.up, ahead);
        var aside = Mathf.Clamp(Vector3.Dot(hand - eyes, right) * HandGain, -MostAside, MostAside);
        var further = Mathf.Clamp((Vector3.Dot(hand - eyes, ahead) - UsualReach) * HandGain, -MostAhead, MostAhead);
        return _spot.OnGround(_spot.Middle + right * aside + ahead * further);
    }

    /// <summary>For something that leaves from here now, and lands there after the time that everything takes to fall.</summary>
    private static Vector3 VelocityTo(Vector3 goal, Vector3 from) => (goal - from) / FallTime + Vector3.up * (.5f * Gravity * FallTime);

    private void Vibrate(float strength)
    {
        var pointer = PlayerRig.PointerOf(ButtonOf(0).UsedBy);
        if (pointer != null)
            pointer.Vibrate(strength, VibrationDuration);
    }
}
