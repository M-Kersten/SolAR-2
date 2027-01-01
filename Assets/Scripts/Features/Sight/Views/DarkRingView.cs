using System.Collections;
using UnityEngine;

/// <summary>
/// In the shadow of Neptune. The sun goes under, the lanterns go out, and then the player puts out the last light themselves. Whoever dares to wait sees more
/// and more: first the stars, then the ring. In that ring they look for a piece that is called Courage.
/// </summary>
[DefaultExecutionOrder(180)]
public class DarkRingView : SightView
{
    // The last part of the names of the lines
    private const string AskMoment = "Ask";
    private const string RingMoment = "Ring";
    private const string FindMoment = "Find";
    private const string GoneMoment = "Gone";
    private const string YoursMoment = "Yours";
    /// <summary>For each piece that is still there. The fourth is gone.</summary>
    private static readonly string[] PieceMoments = { "Brother", "Equal", "Free" };
    private const int LampChoice = 3;

    /// <summary>Of the sun when it is gone. Without any sunlight at all, things on the deck think that they are in a room with lamps.</summary>
    private const float LeastSunlight = .004f;

    // Where the sun is, from the middle of the planet, in half the width of that
    private const float SunBefore = -1.2f;
    private const float SunBehind = -.62f;
    private const float SunAlmostOut = .72f;
    private const float SunAfter = 1.16f;

    // In seconds
    /// <summary>Until the clouds are open, or nobody sees it go.</summary>
    private const float SunWaits = 3;
    private const float SunSetsIn = 4.6f;
    private const float SunRisesIn = 4.2f;
    /// <summary>It goes on behind the planet, so slowly that they only notice it at the edge.</summary>
    private const float SunCrossesIn = 75;
    private const float QuietBefore = .9f;
    private const float LanternsOutFor = 1.1f;
    private const float Patience = 13;
    private const float NothingFor = 2.3f;
    private const float RingLineAfter = 15.5f;
    private const float RingLineAfterAgain = 8;
    private const float HoldsHandFor = 3.2f;
    private const float SearchPatience = 11;
    private const float PointsFor = 2.2f;
    private const float LampFlies = .8f;
    private const float LongestWaitForLook = 7;
    private const float LooksAhead = 40;

    // What eyes see that get used to the dark: from and until when, in seconds
    private static readonly Vector2 StarsAppear = new(1.6f, 15);
    private static readonly Vector2 RingAppears = new(8.5f, 17);
    private const float AllOfRing = .9f;
    /// <summary>When there is light again, that is over much faster.</summary>
    private const float DazzledIn = 1.3f;
    private const float FastEyes = 2;
    private const float StarsInLight = .20f;
    private const float StarsByLamp = .34f;
    private const float StarsInDark = 1.75f;

    // How bright a piece of the ring is while they point at it, and after they know its name
    private const float FoundGlow = .30f;
    private const float GlowSpeed = 3;

    // The drawn circle where the fourth should be. In degrees and seconds
    private const float GapRadius = 2.1f;
    private const float GapDrawnIn = 1.6f;
    private const float GapStrength = .85f;

    // Notes that belong together. The last one only sounds when the light comes back
    private static readonly float[] Notes = { .5f, .63f, .75f, 1 };

    private static readonly int DarkSight = Shader.PropertyToID("_DarkSight");
    private static readonly int DarkPieces = Shader.PropertyToID("_DarkPieces");

    [SerializeField, Tooltip("In the hand of the robot, and later on the rail")]
    private HandLampView _lamp;

    [SerializeField, Tooltip("The middle of that lamp")]
    private Transform _lampMiddle;

    [SerializeField, Tooltip("Where the robot holds it")]
    private Transform _handle;

    [SerializeField]
    private Light _sun;

    [SerializeField, Tooltip("The pieces. It moves with the eyes, because the ring is as far away as the sky")]
    private Transform _around;

    [SerializeField, Tooltip("Where the four pieces of the ring are. The last one is gone")]
    private Transform[] _pieces;

    [SerializeField, Tooltip("Around the place where the fourth should be")]
    private DrawnRingView _gap;

    [SerializeField, Tooltip("What the robot says in the dark, while it holds out its hand")]
    private DialogItem _wait;

    [Header("Sounds")]
    [SerializeField, Tooltip("The old boards of the deck, as long as there is light")]
    private BackgroundSoundView _creaks;

    [SerializeField, Tooltip("A loop, as loud as the ring is bright")]
    private BackgroundSoundView _hum;

    [SerializeField]
    private AudioSource _note;

    [SerializeField, Tooltip("The sun comes back")]
    private AudioSource _sunrise;

    private readonly bool[] _isFound = new bool[PieceMoments.Length];
    private Vector4 _glow;
    private Vector4 _glowGoal;
    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private DeckLightView _lanterns;
    private Flight _flight;
    private LampPlace _lampPlace;
    private Vector3 _onRail;
    private Coroutine _story;
    private float _brightness;
    private float _sunAt = SunBefore;
    private float _inDark;
    private float _eyes = 1;
    private float _stars = StarsInLight;
    private float _ring;
    private float _gapDrawn;
    private float _quiet;
    private float _waited;
    private bool _isDocked;
    private bool _isDark;
    private bool _isAnswered;
    private bool _asksForHand;
    private bool _isSearching;
    private bool _showsGap;
    private bool _isMet;
    private bool _hidesCircles;

    private enum LampPlace { Backpack, Robot, Rail }

    public override bool IsFinished => _isMet;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _lanterns = GetComponentInParent<DeckLightView>();
        _onRail = _lamp.transform.localPosition;
        _flight = new Flight(_lamp.transform, LampFlies);
        _brightness = _sun.intensity;
        _hum.Strength = 0;
        _landmarkModel.OnDocked += Arrive;
        _landmarkModel.OnSetSail += PackUp;
        _botModel.OnHeardYes += TakeFromRobot;
    }

    /// <summary>Not earlier: the lamp has to be awake for it.</summary>
    private void Start() => MakeLight();

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnDocked -= Arrive;
        _landmarkModel.OnSetSail -= PackUp;
        _botModel.OnHeardYes -= TakeFromRobot;
        // When the whole game closes, the robot may be gone already
        if (gameObject.scene.isLoaded)
            CalmRobot();
    }

    private void Arrive()
    {
        _isDocked = _landmarkModel.Current == Stop.Landmark;
        if (_isDocked && _story == null && !_isMet)
            _story = StartCoroutine(Meet());
    }

    /// <summary>Nobody sails away in the dark.</summary>
    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        StopAllCoroutines();
        _story = null;
        CalmRobot();
        _lamp.IsAlone = false;
        HushMusic(false);
        (_isDark, _isSearching, _showsGap, _lampPlace) = (false, false, false, _lampPlace == LampPlace.Rail ? LampPlace.Rail : LampPlace.Backpack);
    }

    protected override bool CanChoose(int choice) => choice == LampChoice ? _isMet : _isDark && (_isMet || _isSearching && !_isFound[choice]);

    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        _story = null;
        CalmRobot();
        MakeLight();
    }

    /// <summary>As the player found it: the sun is still there.</summary>
    private void MakeLight()
    {
        (_isMet, _isDark, _isSearching, _showsGap, _isAnswered) = (false, false, false, false, false);
        (_sunAt, _inDark, _stars, _ring, _gapDrawn, _eyes) = (SunBefore, 0, StarsInLight, 0, 0, 1);
        _glow = _glowGoal = Vector4.zero;
        for (var i = 0; i < _isFound.Length; i++)
            _isFound[i] = false;
        _lampPlace = LampPlace.Backpack;
        _lamp.Restore(false);
        _lamp.IsAlone = false;
        _lamp.transform.localScale = Vector3.zero;
        ShowSky();
    }

    private void CalmRobot()
    {
        HideCircles(false);
        _lanterns.BlowOut(false);
        if (_botModel.Thing == _lampMiddle)
            _botController.WithdrawThing();
        LetGoOfHand();
        _botController.PutAway(_handle);
    }

    private void LetGoOfHand()
    {
        if (!_asksForHand)
            return;

        _asksForHand = false;
        _botController.LetGoOfHand();
    }

    // --- The story ---

    /// <summary>It gets darker in three steps. The player does the last one.</summary>
    private IEnumerator Meet()
    {
        yield return new WaitForSeconds(SunWaits);
        yield return MoveSun(SunBehind, SunSetsIn);
        yield return new WaitUntil(() => _quiet > QuietBefore && _guideController.TryDropQuestion());

        // Only one lantern is left, and the robot has that
        _lanterns.BlowOut(true);
        yield return new WaitForSeconds(LanternsOutFor);
        _lampPlace = LampPlace.Robot;
        _lamp.IsAlone = true;
        _lamp.Switch(true);
        _botController.OfferThing(_lampMiddle);
        _flight.Begin();
        yield return Say(AskMoment);
        for (var waited = 0f; !_isAnswered && waited < Patience; waited += IsReading ? 0 : Time.deltaTime)
            yield return null;
        yield return new WaitUntil(() => _isAnswered || !IsReading);
        if (!_isAnswered)
        {
            PutOut();
            _botController.WithdrawThing();
        }

        yield return new WaitForSeconds(NothingFor);
        _lampPlace = LampPlace.Backpack;
        yield return new WaitUntil(() => CanTalk && _guideController.TryDropQuestion());
        _asksForHand = true;
        _botController.AskForHand(_wait, true);
        yield return new WaitUntil(() => _inDark > RingLineAfter && !IsReading);
        yield return WaitForLook();
        yield return Say(RingMoment);
        yield return Rest(HoldsHandFor);
        LetGoOfHand();
        yield return Say(FindMoment);
        (_isSearching, _waited) = (true, 0);
    }

    /// <summary>The player took hold of the lamp, and that puts it out. Or of its hand, and then the robot doesn't let go by itself.</summary>
    private void TakeFromRobot(Transform playerHand)
    {
        if (!_isDocked || _isMet)
            return;

        _guideController.GiveTime();
        if (_botModel.Thing == _lampMiddle && !_isAnswered)
            PutOut();
    }

    private void PutOut()
    {
        _isAnswered = true;
        _lamp.Switch(false);
        _isDark = true;
        HushMusic(true);
    }

    /// <summary>The player points at a piece of the ring. After the story also at the lamp, and then it gets dark or light again.</summary>
    public override IEnumerator Show()
    {
        if (Chosen == LampChoice)
        {
            yield return _isDark ? MakeDay() : MakeNight();
            yield break;
        }

        _isSearching = false;
        yield return TellName(Chosen);
        _isFound[Chosen] = true;
        if (_isMet)
            yield break;

        if (System.Array.IndexOf(_isFound, false) >= 0)
        {
            (_isSearching, _waited) = (true, 0);
            yield break;
        }

        yield return MissTheLast();
        _isMet = true;
    }

    private IEnumerator TellName(int piece)
    {
        _glowGoal[piece] = 1;
        PlayNote(piece);
        PlayerRig.Vibrate(.35f, .08f);
        yield return Say(PieceMoments[piece]);
        yield return Rest(.5f);
        _glowGoal[piece] = FoundGlow;
    }

    private IEnumerator MissTheLast()
    {
        yield return Rest(.6f);
        _showsGap = true;
        _botController.PointAt(_pieces[^1], PointsFor * 2);
        yield return Say(GoneMoment);
        yield return Rest(1.4f);
        _showsGap = false;

        // The lamp comes back to the rail, and the robot lights it
        _lampPlace = LampPlace.Rail;
        _flight.Begin();
        _botController.Bring(_handle, BotHand.Right);
        yield return Rest(1.5f);
        _lamp.IsAlone = true;
        _lamp.Switch(true);
        PlayNote(_pieces.Length - 1);
        yield return Rest(.7f);
        yield return Say(YoursMoment);
        yield return Rest(1);
        _botController.PutAway(_handle);
        yield return MakeDay();
    }

    private IEnumerator MakeDay()
    {
        _sunAt = Mathf.Max(_sunAt, SunAlmostOut);
        _sunrise.Play();
        HushMusic(false);
        yield return MoveSun(SunAfter, SunRisesIn);
        _isDark = false;
        _lamp.IsAlone = false;
        _lamp.Switch(true);
        _lanterns.BlowOut(false);
    }

    /// <summary>Once more around the planet.</summary>
    private IEnumerator MakeNight()
    {
        _lamp.Switch(false);
        if (_sunAt > 1)
            _sunAt = SunBefore;
        yield return MoveSun(SunBehind, SunSetsIn * .6f);
        _lanterns.BlowOut(true);
        _isDark = true;
        HushMusic(true);
        yield return Rest(RingLineAfterAgain);
    }

    private void PlayNote(int number)
    {
        _note.pitch = Notes[number];
        _note.Play();
    }

    private IEnumerator MoveSun(float goal, float duration)
    {
        var start = _sunAt;
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            _sunAt = Mathf.Lerp(start, goal, time / duration);
            yield return null;
        }

        _sunAt = goal;
    }

    /// <summary>The time doesn't pass while they read.</summary>
    private IEnumerator Rest(float duration)
    {
        for (var rested = 0f; rested < duration; rested += IsReading ? 0 : Time.deltaTime)
            yield return null;
    }

    private IEnumerator WaitForLook()
    {
        for (var waited = 0f; waited < LongestWaitForLook && Vector3.Angle(PlayerRig.FlatForward, PlayerRig.FlatDirectionTo(_pieces[1].position)) > LooksAhead; waited += Time.deltaTime)
            yield return null;
    }

    // --- In every frame ---

    protected override void Update()
    {
        base.Update();
        _quiet = CanTalk ? _quiet + Time.deltaTime : 0;
        if (_isDocked && !_isMet)
            _guideController.GiveTime();
        if (_isDocked && _isSearching)
            HelpSearching();
        // In the end it comes out on the other side
        if (_isDark && _sunAt < SunAlmostOut)
            _sunAt = Mathf.MoveTowards(_sunAt, SunAlmostOut, Time.deltaTime * (SunAlmostOut - SunBehind) / SunCrossesIn);

        GetUsedToLight();
        ShowSky();
        ShowGap();
        HideCircles(_isDark && _ring < AllOfRing);
    }

    /// <summary>In the first seconds of the dark there is nothing to go to, so there are no circles in the sky.</summary>
    private void HideCircles(bool areHidden)
    {
        if (_hidesCircles == areHidden)
            return;

        _hidesCircles = PlayerRig.HasBusyHands = areHidden;
    }

    /// <summary>After the hands and the head have moved.</summary>
    private void LateUpdate()
    {
        _around.position = PlayerRig.Camera.transform.position;
        MoveLamp();
    }

    /// <summary>For who doesn't point at anything, the robot finds the next one.</summary>
    private void HelpSearching()
    {
        var next = System.Array.IndexOf(_isFound, false);
        if (IsReading || next < 0 || !ButtonOf(next).IsOffered)
            return;

        for (var i = 0; i < PieceMoments.Length; i++)
        {
            if (!_isFound[i])
                _glowGoal[i] = ButtonOf(i).Progress > 0 ? .3f + .7f * ButtonOf(i).Progress : 0;
        }

        _waited += _glowGoal.sqrMagnitude > .3f || DialogController.IsTalking ? 0 : Time.deltaTime;
        if (_waited < SearchPatience)
            return;

        _waited = 0;
        StartCoroutine(FindIt(next));
    }

    private IEnumerator FindIt(int piece)
    {
        _botController.PointAt(_pieces[piece], PointsFor);
        yield return new WaitForSeconds(PointsFor * .6f);
        if (ButtonOf(piece).IsOffered)
            ButtonOf(piece).Choose();
    }

    private void GetUsedToLight()
    {
        _inDark = _isDark ? _inDark + Time.deltaTime * (_isMet ? FastEyes : 1) : 0;
        var isByLamp = _lamp.IsAlone && _lamp.Light > .1f;
        var stars = isByLamp && !_isDark ? StarsByLamp : Mathf.Lerp(StarsInLight, StarsInDark, Mathf.SmoothStep(0, 1, Mathf.InverseLerp(StarsAppear.x, StarsAppear.y, _inDark)));
        var ring = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(RingAppears.x, RingAppears.y, _inDark));
        _stars = Mathf.MoveTowards(_stars, stars, Time.deltaTime * StarsInDark / DazzledIn);
        _ring = Mathf.MoveTowards(_ring, ring, Time.deltaTime / DazzledIn);
        // The deck goes quiet when they do, and then the ring has a sound
        _eyes = Mathf.MoveTowards(_eyes, _isDark ? 0 : 1, Time.deltaTime / 1.6f);
        _creaks.Strength = _eyes;
        _hum.Strength = _ring;
        for (var i = 0; i < _pieces.Length; i++)
            _glow[i] = Mathf.Lerp(_glow[i], _glowGoal[i], Smoothing.Step(GlowSpeed));
    }

    private void ShowSky()
    {
        Shader.SetGlobalVector(DarkSight, new Vector4(_stars, _ring, _sunAt, 1));
        Shader.SetGlobalVector(DarkPieces, _glow * _ring);
        _sun.intensity = Mathf.Max(LeastSunlight, _brightness * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.97f, 1.10f, Mathf.Abs(_sunAt))));
    }

    private void ShowGap()
    {
        _gapDrawn = Mathf.MoveTowards(_gapDrawn, _showsGap ? 1 : 0, Time.deltaTime / GapDrawnIn);
        if (_gapDrawn > 0)
            _gap.Show(_pieces[^1].position, GapRadius, GapStrength * (_showsGap ? 1 : _gapDrawn), _showsGap ? Mathf.SmoothStep(0, 1, _gapDrawn) : 1);
        else
            _gap.Hide();
    }

    private void MoveLamp()
    {
        var isWithRobot = _lampPlace == LampPlace.Robot && (_isAnswered || _botModel.CurrentBotState == BotState.OfferThing);
        var (place, size) = _lampPlace == LampPlace.Rail ? (transform.TransformPoint(_onRail), 1f)
            : isWithRobot && !IsReading ? (_botModel.OfferedHand.position, 1f) : (_botModel.Backpack.position, 0f);
        _flight.Move(place, transform.rotation, size);
    }
}
