using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The last day of Triton. The player grabs Neptune in the sky and pulls it closer, three times, a billion years each time. The ground starts to groan, then the
/// whole moon breaks under the deck, and out of the pieces grows a ring around Neptune. Who grabs the planet after that turns back the time.
/// </summary>
public class LastDayView : SightView
{
    // The last part of the names of the lines
    private const string OneMoment = "One";
    private const string GroanMoment = "Groan";
    private const string RingMoment = "Ring";

    private const int LastPull = 3;

    // Of a pull
    /// <summary>In metres. For the arm of a child who sits.</summary>
    private const float PullLength = .20f;
    /// <summary>In seconds. A hand that only points gets it closer too.</summary>
    private const float AloneAfter = .5f;
    private const float AloneFor = 2.8f;
    /// <summary>It is a whole planet, so it always comes with some delay.</summary>
    private const float Heaviness = 2.6f;
    private const float Fastest = .95f;
    private const float AlmostThere = .985f;
    /// <summary>A fist in front of the planet is as clear as pointing at it. In degrees, and from 0 to 1.</summary>
    private const float InFrontOf = 13;
    private const float Fist = .62f;
    private const float FurthestHand = .24f;

    // For who does nothing, in seconds
    private const float Patience = 14;
    private const float PatienceLater = 7;
    private const float ExampleTime = 1.3f;

    // Of the ground, in seconds
    private const float GroansFor = 2.4f;
    private const float TremblesFor = 2.6f;
    private const float AsksForHandAfter = .7f;
    private const float RingFrom = 6;
    private const float RingGrowsFor = 11;
    private const float RingLineAfter = 12;
    private const float HoldsOnFor = 1.5f;
    private const float WondersFor = 2.5f;
    /// <summary>From there on nothing changes any more.</summary>
    private const float AllGone = 40;

    private const float TurnsBackIn = 4.2f;

    // From 0 to 1
    private const float SmallTremble = .35f;
    private const float FirstGaps = .5f;

    private const float BuzzInterval = .08f;
    private const float PullBuzz = .45f;
    private const float TrembleBuzz = .55f;
    private const float SoundSpeed = 5;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private MoonBreakView _moon;

    [SerializeField, Tooltip("What the robot says when it holds out its hand")]
    private DialogItem _holdTight;

    [SerializeField, Tooltip("Dust that the blow throws over the ground")]
    private LandingDustView _dust;

    [Header("Sounds")]
    [SerializeField]
    private AudioSource _grabSound;

    [SerializeField, Tooltip("A loop, as loud as the planet is fast")]
    private AudioSource _pullSound;

    [SerializeField, Tooltip("A loop, as loud as the ground trembles")]
    private AudioSource _rumbleSound;

    [SerializeField]
    private AudioSource _groanSound;

    [SerializeField]
    private AudioSource _crackSound;

    [SerializeField]
    private AudioSource _breakSound;

    [SerializeField]
    private AudioSource _ringSound;

    [SerializeField, Tooltip("The time goes back")]
    private AudioSource _backSound;

    private readonly HandGrip[] _grips = new HandGrip[Hands.Length];
    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private DeckLightView _lanterns;
    private float _pullVolume;
    private float _rumbleVolume;
    private float _speed;
    private float _tremblingGoal;
    private float _buzzAt;
    private float _waited;
    private int _pulled;
    /// <summary>The hand that has the planet, or -1.</summary>
    private int _holding = -1;
    private bool _isDocked;
    private bool _isBusy;
    private bool _isBreaking;
    private bool _isTurningBack;
    private bool _asksForHand;
    private bool _isMet;

    public override bool IsFinished => _isMet;
    protected override bool KeepsHandsBusy => true;
    protected override bool NeedsBeams => _holding < 0 && !_isBreaking;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _lanterns = GetComponentInParent<DeckLightView>();
        for (var i = 0; i < Hands.Length; i++)
            _grips[i] = new HandGrip();
        (_pullVolume, _rumbleVolume) = (_pullSound.volume, _rumbleSound.volume);
        _landmarkModel.OnDocked += Arrive;
        _landmarkModel.OnSetSail += PackUp;
        _botModel.OnHeardYes += HoldTight;
        MakeWhole();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnDocked -= Arrive;
        _landmarkModel.OnSetSail -= PackUp;
        _botModel.OnHeardYes -= HoldTight;
        // When the whole game closes, the robot may be gone already
        if (gameObject.scene.isLoaded)
            LetGoOfHand();
    }

    private void Arrive() => (_isDocked, _waited) = (_landmarkModel.Current == Stop.Landmark, 0);

    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        HushMusic(false);
        LetGoOfHand();
    }

    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        _isMet = false;
        LetGoOfHand();
        MakeWhole();
    }

    private void MakeWhole()
    {
        (_isBusy, _isBreaking, _isTurningBack) = (false, false, false);
        (_pulled, _holding, _tremblingGoal, _speed) = (0, -1, 0, 0);
        (_moon.Pulls, _moon.SecondsBroken, _moon.Trembling, _moon.Cracked, _moon.RingGrown) = (0, 0, 0, 0, 0);
        foreach (var sound in new[] { _pullSound, _rumbleSound })
        {
            sound.volume = 0;
            sound.Stop();
        }
    }

    /// <summary>The player took its hand. Now the robot doesn't let go by itself, until the ring is there.</summary>
    private void HoldTight(Transform playerHand)
    {
        if (_asksForHand)
            _guideController.GiveTime();
    }

    private void LetGoOfHand()
    {
        if (!_asksForHand)
            return;

        _asksForHand = false;
        _botController.LetGoOfHand();
    }

    // --- The story ---

    public override IEnumerator Show()
    {
        _isBusy = true;
        if (_pulled == LastPull)
        {
            yield return TurnBack();
        }
        else
        {
            yield return PullCloser();
            _pulled++;
            if (_pulled == 1)
                yield return TellOnce(OneMoment);
            else if (_pulled < LastPull)
                yield return Groan();
            else
                yield return Break();
        }

        (_isBusy, _waited) = (false, 0);
    }

    /// <summary>The second time the player knows it.</summary>
    private IEnumerator TellOnce(string moment)
    {
        if (!_isMet)
            yield return Say(moment);
    }

    /// <summary>The hand of the player pulls it. Who only points at it sees it come by itself.</summary>
    private IEnumerator PullCloser()
    {
        _grabSound.Play();
        _pullSound.Play();
        var hand = HoldingHand();
        _holding = hand;
        if (hand >= 0)
            PlayerRig.PointerOf(Hands[hand])?.Vibrate(.7f, .06f);
        var start = hand >= 0 ? Reach(hand) : 0;
        var (from, goal) = ((float)_pulled, 0f);
        for (var time = 0f; _moon.Pulls < from + AlmostThere; time += Time.deltaTime)
        {
            var isHeld = hand >= 0 && _grips[hand].Read(Hands[hand]);
            goal = Mathf.Max(goal, isHeld ? (start - Reach(hand)) / PullLength : 0);
            goal = Mathf.Max(goal, Mathf.SmoothStep(0, 1, (time - AloneAfter) / AloneFor));
            var wanted = (from + Mathf.Clamp01(goal) - _moon.Pulls) * Heaviness;
            _speed = Mathf.Lerp(_speed, Mathf.Min(wanted, Fastest), Smoothing.Step(6));
            _moon.Pulls += Mathf.Max(_speed, .02f) * Time.deltaTime;
            Buzz(PullBuzz * _speed);
            yield return null;
        }

        (_moon.Pulls, _speed, _holding) = (from + 1, 0, -1);
    }

    /// <summary>The ground feels it for the first time.</summary>
    private IEnumerator Groan()
    {
        _groanSound.Play();
        _rumbleSound.Play();
        _lanterns.Shake();
        _tremblingGoal = 1;
        if (!_isMet)
        {
            HushMusic(true);
            _botController.Bump(1.2f);
            _botController.Move(BotAnimation.Do_Shock_And_Awe);
        }

        for (var time = 0f; time < GroansFor; time += Time.deltaTime)
        {
            _moon.Cracked = FirstGaps * Mathf.SmoothStep(0, 1, time / GroansFor);
            Buzz(TrembleBuzz * _moon.Trembling);
            yield return null;
        }

        // It never becomes quite still again
        _tremblingGoal = SmallTremble;
        yield return TellOnce(GroanMoment);
    }

    private IEnumerator Break()
    {
        _isBreaking = true;
        _tremblingGoal = 1;
        _groanSound.Play();
        for (var time = 0f; time < TremblesFor; time += Time.deltaTime)
        {
            _moon.Cracked = Mathf.Lerp(FirstGaps, 1, time / TremblesFor);
            Buzz(TrembleBuzz + .4f * time / TremblesFor);
            yield return null;
        }

        _crackSound.Play();
        _breakSound.Play();
        PlayerRig.Vibrate(1, .8f);
        _lanterns.Shake();
        _dust.Blow();
        _botController.Bump(1.6f);
        _tremblingGoal = 0;
        _moon.SecondsBroken = .001f;
        if (!_isMet)
        {
            // It says so while it comes, and whoever takes its hand feels its heart
            yield return new WaitForSeconds(AsksForHandAfter);
            _asksForHand = true;
            _botController.AskForHand(_holdTight, true);
        }

        yield return new WaitUntil(() => _moon.SecondsBroken > RingLineAfter && !IsReading);
        HushMusic(false);
        yield return TellOnce(RingMoment);
        yield return new WaitForSeconds(_isMet ? 0 : HoldsOnFor);
        LetGoOfHand();
        yield return new WaitForSeconds(WondersFor);
        (_isBreaking, _isMet) = (false, true);
    }

    /// <summary>All pieces go back to where they were, and Neptune with them.</summary>
    private IEnumerator TurnBack()
    {
        _backSound.Play();
        // What is out of sight doesn't have to come back first
        var (broken, grown) = (Mathf.Min(_moon.SecondsBroken, RingFrom * 2), _moon.RingGrown);
        (_isBreaking, _isTurningBack) = (true, true);
        for (var time = 0f; time < TurnsBackIn; time += Time.deltaTime)
        {
            var left = 1 - Mathf.SmoothStep(0, 1, time / TurnsBackIn);
            _moon.SecondsBroken = broken * left;
            _moon.RingGrown = grown * Mathf.Clamp01(left * 2 - 1);
            _moon.Cracked = left;
            _moon.Pulls = LastPull * Mathf.Clamp01(left * 1.4f);
            Buzz(PullBuzz * left);
            yield return null;
        }

        MakeWhole();
        _isBusy = true;
    }

    // --- In every frame ---

    protected override void Update()
    {
        base.Update();
        if (_isBusy)
            _guideController.GiveTime();
        else if (_isDocked)
            WaitForHand();

        if (_moon.SecondsBroken > 0 && !_isTurningBack)
            FallApart();

        _moon.Trembling = Mathf.MoveTowards(_moon.Trembling, _tremblingGoal, Time.deltaTime * (_tremblingGoal > _moon.Trembling ? .7f : 1.4f));
        _rumbleSound.volume = Mathf.Lerp(_rumbleSound.volume, _rumbleVolume * _moon.Trembling, Smoothing.Step(SoundSpeed));
        _pullSound.volume = Mathf.Lerp(_pullSound.volume, _pullVolume * Mathf.Clamp01(_speed / Fastest), Smoothing.Step(SoundSpeed));
        _pullSound.pitch = .7f + .18f * _moon.Pulls;
    }

    private void FallApart()
    {
        var before = _moon.SecondsBroken;
        _moon.SecondsBroken = Mathf.Min(before + Time.deltaTime, AllGone);
        _moon.RingGrown = Mathf.Clamp01((_moon.SecondsBroken - RingFrom) / RingGrowsFor);
        if (before < RingFrom && _moon.SecondsBroken >= RingFrom)
            _ringSound.Play();
    }

    /// <summary>A fist in front of the planet grabs it. When nobody does anything, the robot does it.</summary>
    private void WaitForHand()
    {
        var button = ButtonOf(0);
        if (!button.IsOffered || IsReading)
            return;

        if (!_isMet)
            _guideController.GiveTime();
        for (var i = 0; i < Hands.Length; i++)
        {
            if (_grips[i].Read(Hands[i]) && _grips[i].Strength > Fist && IsInFront(_grips[i].Palm.position))
            {
                button.Choose();
                return;
            }
        }

        _waited += button.Progress > 0 || DialogController.IsTalking ? 0 : Time.deltaTime;
        if (_isMet || _waited < (_pulled == 0 ? Patience : PatienceLater))
            return;

        _waited = 0;
        StartCoroutine(ShowHow());
    }

    /// <summary>The robot points at it, and then it comes.</summary>
    private IEnumerator ShowHow()
    {
        _botController.PointAt(_moon.Planet, ExampleTime + 1);
        yield return new WaitForSeconds(ExampleTime);
        if (ButtonOf(0).IsOffered)
            ButtonOf(0).Choose();
    }

    // --- The hand that holds it ---

    private Vector3 Eyes => PlayerRig.Camera.transform.position;

    private bool IsInFront(Vector3 place) =>
        Vector3.Distance(place, Eyes) > FurthestHand && Vector3.Angle(place - Eyes, _moon.ToPlanet) < InFrontOf + Mathf.Asin(_moon.Planet.lossyScale.x / _moon.ToPlanet.magnitude) * Mathf.Rad2Deg * .8f;

    /// <summary>The one that squeezes the most, and otherwise the one that pointed. -1 when there is none.</summary>
    private int HoldingHand()
    {
        var (best, strength) = (-1, .3f);
        for (var i = 0; i < Hands.Length; i++)
        {
            if (!_grips[i].Read(Hands[i]))
                continue;

            var isUsed = ButtonOf(0).UsedBy == Hands[i] ? .1f : 0;
            if (_grips[i].Strength + isUsed > strength)
                (best, strength) = (i, _grips[i].Strength + isUsed);
        }

        return best;
    }

    /// <summary>How far the hand is from the player, in the direction of the planet.</summary>
    private float Reach(int hand) => Vector3.Dot(_grips[hand].Palm.position - Eyes, _moon.ToPlanet.normalized);

    private void Buzz(float strength)
    {
        if (Time.time < _buzzAt || strength <= 0)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(Mathf.Min(1, strength), BuzzInterval * .6f);
    }
}
