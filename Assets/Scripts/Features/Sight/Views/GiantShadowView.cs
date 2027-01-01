using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Inside the dark storm of Neptune. The player and the robot count from the lightning to the thunder, until it strikes right behind them, and then a
/// giant astronaut stands in the clouds. It is their own shadow. With a lamp behind them they make it as funny as they like.
/// </summary>
public class GiantShadowView : SightView
{
    // The last part of the names of the lines
    private const string CountMoment = "Count";
    private const string AgainMoment = "Again";
    private const string OneMoment = "One";
    private const string WhoMoment = "Who";
    private const string BiggerMoment = "Bigger";
    private const string WaveMoment = "Wave";
    private const string YouMoment = "You";
    private const string UsMoment = "Us";
    private const string PlayMoment = "Play";
    private const string MeMoment = "Me";

    // Which strike of the storm
    private const int FarStrike = 0;
    private const int CloseStrike = 1;
    private const int HighStrike = 3;

    // In seconds
    /// <summary>After the deck has arrived. By then the robot has said that they count together.</summary>
    private const float StartsAfter = 4.4f;
    private const float QuietBefore = .6f;
    private const float CountsAfter = .3f;
    private const float Suspense = 1.3f;
    private const float RestBetweenStrikes = 1.9f;
    private const float LongestWaitForLook = 6;
    private const float Patience = 12;
    private const float PlaysFor = 27;
    /// <summary>For somebody who doesn't move.</summary>
    private const float PlaysAtLeast = 11;
    private const float MovedLately = 5;
    private const float RobotFlies = 1.5f;
    private static readonly Vector2 BetweenGrumbles = new(8, 14);

    // The lightning behind the player lingers between all those clouds, so they have time to see who stands there. In seconds
    private const float FadeOfStrike = .16f;
    private const float Lingering = .42f;
    private const float FirstLingers = 2.1f;
    private const float SecondLingers = 2.6f;
    private const float WaveLingers = 6.5f;
    /// <summary>In seconds: the colors around its head, once they know who it is.</summary>
    private const float RingAppears = 1.4f;

    // Where that lightning is: so far behind the player, and so high above the deck. Closer by is a larger giant
    private static readonly Vector2 FarBehind = new(4.6f, .9f);
    private static readonly Vector2 HalfwayBehind = new(3.8f, .80f);
    private static readonly Vector2 CloseBehind = new(2.5f, .60f);
    /// <summary>In seconds. The giant comes closer while they look at it.</summary>
    private const float ComesCloser = 1.5f;
    private const float SizeOfLightning = .022f;
    private const float SizeOfLamp = .016f;
    private const float LooksAhead = 42;

    // What counts as waving: a hand up in the air, or a hand that goes to and fro. In metres from the eyes, and per second
    private const float HandUp = -.16f;
    private const float HandUpFor = .35f;
    private const float ChestHigh = -.42f;
    private const float WaveSpeed = .45f;
    private const float WaveTurns = 3;
    private const float LongestTurn = .8f;
    /// <summary>With a hand this high the giant commands the lightning.</summary>
    private const float HandAboveHead = .16f;
    private const float MovingHand = .25f;

    // The robot rather stays close to the player. In metres from their eyes: aside, up and ahead
    private static readonly Vector3 BesideHead = new(.43f, -.10f, .12f);
    private const float Shivers = .0035f;
    private const float ShiverSpeed = 47;
    private const float HideSpeed = 3.2f;
    /// <summary>From the flame, where its own shadow is as large as that of the player.</summary>
    private static readonly Vector3 InLampLight = new(.27f, .17f, .60f);

    // How the lamp swings in its hand, in metres
    private const float LampUp = .05f;
    private const float LampSwings = .07f;

    private const float CrashBuzz = .35f;
    private const float RumbleBuzz = .22f;

    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField]
    private ThunderstormView _storm;

    [SerializeField]
    private CloudShadowView _shadow;

    [SerializeField]
    private HandLampView _lamp;

    [SerializeField, Tooltip("Where the robot holds the lamp")]
    private Transform _handle;

    [SerializeField, Tooltip("The middle of the clouds where the giant stands")]
    private Transform _wall;

    [SerializeField, Tooltip("Thunder right behind the player")]
    private AudioSource _crash;

    [SerializeField, Tooltip("How bright lightning is on those clouds: red, green and blue")]
    private Vector3 _lightning = new(2, 2, 2.9f);

    [SerializeField, Tooltip("The same for the lamp")]
    private Vector3 _lampLight = new(1.7f, 1.08f, .52f);

    [SerializeField, Tooltip("Light on the deck of the lightning behind the player")]
    private Vector3 _onDeck = new(.50f, .50f, .70f);

    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private DeckLightView _lanterns;
    private WavingHand[] _hands;
    private Vector3 _lampAtRest;
    private Vector3 _offset;
    private RobotPlace _robotPlace;
    private Coroutine _story;
    private float _sinceDocked;
    private float _quiet;
    private float _nextStrike;
    private float _untilGrumble;
    private float _waited;
    private float _holding;
    private int _side = 1;
    private bool _isDocked;
    private bool _isWaiting;
    private bool _hasWaved;
    private bool _isStriking;
    private bool _isPlaying;
    private bool _hasLamp;
    private bool _isKnown;
    private bool _isMet;

    private enum RobotPlace { Own, BesideHead, InLight }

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
        _hands = new[] { new WavingHand(InteractorHandedness.Left), new WavingHand(InteractorHandedness.Right) };
        _lampAtRest = _lamp.transform.localPosition;
        // Only when this asks for it, or there can be too many flashes after each other
        _storm.WaitsForSign = true;
        // A shadow of a robot would give away who the giant is
        _shadow.HasRobot = false;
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

    private void Arrive()
    {
        (_isDocked, _sinceDocked) = (_landmarkModel.Current == Stop.Landmark, 0);
        if (_isDocked && _story == null && !_isMet)
            _story = StartCoroutine(Meet());
    }

    /// <summary>The deck sails away, and the robot comes along.</summary>
    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        Calm();
    }

    protected override bool CanChoose(int choice) => _isWaiting || _isMet;

    public override void Restore()
    {
        base.Restore();
        Calm();
        (_isMet, _isKnown, _hasWaved, _sinceDocked) = (false, false, false, 0);
        (_shadow.Ring, _shadow.HasRobot) = (0, false);
    }

    /// <summary>Everything as the player found it.</summary>
    private void Calm()
    {
        StopAllCoroutines();
        HushMusic(false);
        _story = null;
        (_isWaiting, _isStriking, _isPlaying) = (false, false, false);
        _shadow.Light = Vector3.zero;
        _lamp.Restore(false);
        _lamp.IsAlone = false;
        _lamp.transform.localPosition = _lampAtRest;
        CalmRobot();
    }

    /// <summary>The robot is at its own place, and the lanterns burn. Also when this place goes away.</summary>
    private void CalmRobot()
    {
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        _lanterns.BlowOut(false);
        LeaveLamp();
        (_robotPlace, _offset) = (RobotPlace.Own, Vector3.zero);
        _botController.Jump(Vector3.zero);
        _botController.LookAt(null);
    }

    // --- The story ---

    /// <summary>The player only has to look and listen, until somebody has to wave.</summary>
    private IEnumerator Meet()
    {
        yield return new WaitUntil(() => _sinceDocked > StartsAfter && _quiet > QuietBefore);
        yield return Count(FarStrike, CountMoment);
        yield return Say(AgainMoment);
        HushMusic(true);
        yield return Rest(Suspense);
        yield return Count(CloseStrike, OneMoment);
        yield return Rest(Suspense);

        yield return WaitForLook();
        yield return new WaitUntil(_guideController.TryDropQuestion);
        var light = StartCoroutine(StrikeBehind(FarBehind, FarBehind, FirstLingers));
        yield return new WaitForSeconds(.8f);
        _botController.LookAt(_wall);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        yield return Say(WhoMoment);
        yield return light;
        yield return Rest(Suspense);

        yield return WaitForLook();
        light = StartCoroutine(StrikeBehind(HalfwayBehind, CloseBehind, SecondLingers));
        yield return new WaitForSeconds(.45f);
        HideBesidePlayer();
        yield return new WaitForSeconds(.35f);
        yield return Say(BiggerMoment);
        yield return light;
        yield return Rest(Suspense / 2);
        yield return new WaitUntil(_guideController.TryDropQuestion);
        yield return Say(WaveMoment);
        (_isWaiting, _waited) = (true, 0);
    }

    /// <summary>They wave, and it waves back.</summary>
    public override IEnumerator Show()
    {
        if (_isMet)
        {
            yield return WaitForRest();
            Strike(HighStrike);
            yield break;
        }

        (_isWaiting, _story) = (false, null);
        // Their hand is still up in the air when the light comes
        var light = StartCoroutine(StrikeBehind(CloseBehind, CloseBehind, WaveLingers));
        if (!_hasWaved)
            _botController.Move(BotAnimation.Do_Wave_Emphatic);
        yield return new WaitForSeconds(_hasWaved ? .7f : 1.2f);
        (_isKnown, _shadow.HasRobot) = (true, true);
        HushMusic(false);
        yield return Say(_hasWaved ? YouMoment : UsMoment);
        yield return light;

        yield return TakeLamp();
        yield return PlayWithShadow();
        yield return Joke();
        _isMet = true;
    }

    private IEnumerator TakeLamp()
    {
        _robotPlace = RobotPlace.Own;
        _botController.LookAt(null);
        yield return new WaitUntil(() => !IsReading);
        _hasLamp = true;
        _shadow.HasRobot = false;
        _botController.Bring(_handle, BotHand.Right);
        yield return new WaitUntil(() => CanTalk);
        Remark(PlayMoment);
        yield return new WaitForSeconds(RobotFlies);
        // The lanterns burn until now, because a storm in the dark is too scary
        _lanterns.BlowOut(true);
        _lamp.IsAlone = true;
        _lamp.Switch(true);
        yield return new WaitUntil(() => !DialogController.IsTalking);
    }

    private IEnumerator PlayWithShadow()
    {
        _isPlaying = true;
        for (var played = 0f; played < PlaysFor && (played < PlaysAtLeast || IsMoving); played += IsReading ? 0 : Time.deltaTime)
            yield return null;
        yield return new WaitUntil(() => CanTalk);
        _isPlaying = false;
    }

    /// <summary>The lamp stays on the rail, and the robot goes to stand in its light.</summary>
    private IEnumerator Joke()
    {
        LeaveLamp();
        _shadow.HasRobot = true;
        // On the side where the clouds go on the longest
        _side = Vector3.Dot(PlayerRig.Camera.transform.position - _lamp.Flame, transform.right) > .1f ? -1 : 1;
        _robotPlace = RobotPlace.InLight;
        yield return Rest(1.7f);
        _botController.Move(BotAnimation.Do_Wave_Emphatic);
        yield return WaitForLook();
        yield return new WaitForSeconds(1.3f);
        yield return Say(MeMoment);
        _robotPlace = RobotPlace.Own;
        // Somebody lights the lanterns again. The lamp stays on, so the player can go on as long as they like
        _lamp.IsAlone = false;
        _lanterns.BlowOut(false);
    }

    /// <summary>The time doesn't pass while they read.</summary>
    private IEnumerator Rest(float duration)
    {
        for (var rested = 0f; rested < duration; rested += IsReading ? 0 : Time.deltaTime)
            yield return null;
    }

    private IEnumerator WaitForRest()
    {
        yield return new WaitUntil(() => Time.time > _nextStrike && !IsReading);
    }

    /// <summary>What happens there is too good to miss. For who keeps looking somewhere else it happens anyway.</summary>
    private IEnumerator WaitForLook()
    {
        for (var waited = 0f; waited < LongestWaitForLook && Vector3.Angle(PlayerRig.FlatForward, PlayerRig.FlatDirectionTo(_wall.position)) > LooksAhead; waited += Time.deltaTime)
            yield return null;
    }

    // --- Lightning ---

    /// <summary>The robot counts from the flash to the thunder.</summary>
    private IEnumerator Count(int strike, string moment)
    {
        yield return new WaitUntil(() => CanTalk);
        yield return WaitForRest();
        Strike(strike);
        yield return new WaitForSeconds(CountsAfter);
        Remark(moment);
        yield return new WaitForSeconds(_storm.DelayOf(strike) - CountsAfter);
        PlayerRig.Vibrate(RumbleBuzz, .5f);
        _botController.Bump(.8f);
        yield return new WaitUntil(() => !DialogController.IsTalking);
        yield return Rest(1.1f);
    }

    private void Strike(int number)
    {
        _nextStrike = Time.time + RestBetweenStrikes;
        _untilGrumble = Random.Range(BetweenGrumbles.x, BetweenGrumbles.y);
        _storm.StrikeNow(number);
    }

    /// <summary>It strikes behind the player, and everything between there and the clouds ahead has a shadow on those.</summary>
    private IEnumerator StrikeBehind(Vector2 from, Vector2 to, float lingers)
    {
        yield return WaitForRest();
        _isStriking = true;
        _nextStrike = Time.time + lingers + RestBetweenStrikes;
        _crash.pitch = Random.Range(.85f, .95f);
        _crash.PlayDelayed(.12f);
        PlayerRig.Vibrate(CrashBuzz, .35f);
        _shadow.Size = SizeOfLightning;
        for (var time = 0f; time < lingers; time += Time.deltaTime)
        {
            // Two flashes like every other strike, and what stays behind them
            var strength = Mathf.Max(LightningFlash.Strength(time, FadeOfStrike), Lingering * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(lingers * .55f, lingers, time))));
            // Straight behind their head, wherever they stand on the deck
            var eyes = PlayerRig.Camera.transform.position;
            var place = Vector2.Lerp(from, to, Mathf.SmoothStep(0, 1, time / ComesCloser));
            _shadow.Lamp = new Vector3(eyes.x, transform.position.y + place.y, eyes.z) - transform.forward * place.x;
            _shadow.Light = _lightning * strength;
            Shader.SetGlobalVector(PassingLight, _onDeck * strength);
            yield return null;
        }

        _shadow.Light = Vector3.zero;
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        _isStriking = false;
    }

    // --- In every frame ---

    protected override void Update()
    {
        base.Update();
        _sinceDocked += Time.deltaTime;
        _quiet = CanTalk ? _quiet + Time.deltaTime : 0;
        if (!_isDocked)
            return;

        if (!_isMet)
            _guideController.GiveTime();
        foreach (var hand in _hands)
            hand.Read(PlayerRig.Camera.transform);
        if (_isWaiting)
            WaitForWave();
        if (_isPlaying || _isMet)
            Command();
        _shadow.Ring = Mathf.MoveTowards(_shadow.Ring, _isKnown ? 1 : 0, Time.deltaTime / RingAppears);
        MoveRobot();
        MoveLamp();
    }

    private bool IsMoving => _hands[0].SinceMoved < MovedLately || _hands[1].SinceMoved < MovedLately;

    private void WaitForWave()
    {
        if (IsReading || !ButtonOf(0).IsOffered)
            return;

        _waited += Time.deltaTime;
        _hasWaved = _hands[0].IsWaving || _hands[1].IsWaving;
        if (_hasWaved || _waited > Patience)
            ButtonOf(0).Choose();
    }

    /// <summary>Who lifts a hand above their head makes it thunder. And without that it grumbles by itself now and then.</summary>
    private void Command()
    {
        _untilGrumble -= Time.deltaTime;
        if (_isStriking || IsReading || Time.time < _nextStrike)
            return;

        if (_hands[0].Commands() || _hands[1].Commands())
        {
            Strike(HighStrike);
            PlayerRig.Vibrate(RumbleBuzz, .4f);
        }
        else if (_untilGrumble < 0 && CanTalk)
            Strike(Random.value < .5f ? FarStrike : CloseStrike);
    }

    // --- The robot and the lamp ---

    private void HideBesidePlayer()
    {
        var eyes = PlayerRig.Camera.transform;
        _side = Vector3.Dot(_botModel.Backpack.position - eyes.position, eyes.right) > 0 ? 1 : -1;
        _robotPlace = RobotPlace.BesideHead;
    }

    private void LeaveLamp()
    {
        if (!_hasLamp)
            return;

        _hasLamp = false;
        _botController.PutAway(_handle);
    }

    private void MoveRobot()
    {
        // It is back from the passport, or from whatever else it had to hold
        if (_hasLamp && _botModel.Handle != _handle && !IsReading)
            _botController.Bring(_handle, BotHand.Right);

        // Somebody else needs its hands now, for example for the passport
        if (_botModel.Place == null)
        {
            _offset = Vector3.zero;
            return;
        }

        var goal = Vector3.zero;
        var home = _botModel.Place.position;
        if (_robotPlace == RobotPlace.BesideHead)
        {
            var eyes = PlayerRig.Camera.transform.position;
            goal = eyes + transform.right * (BesideHead.x * _side) + Vector3.up * BesideHead.y + transform.forward * BesideHead.z - home;
        }
        else if (_robotPlace == RobotPlace.InLight)
        {
            var toPlayer = Quaternion.LookRotation(Vector3.ProjectOnPlane(PlayerRig.Camera.transform.position - _lamp.Flame, Vector3.up));
            goal = _lamp.Flame + toPlayer * new Vector3(InLampLight.x * _side, InLampLight.y, InLampLight.z) - home;
        }

        _offset = Vector3.Lerp(_offset, goal, Smoothing.Step(HideSpeed));
        if (_offset.sqrMagnitude < 1e-6f && _robotPlace == RobotPlace.Own)
            _offset = Vector3.zero;
        var shiver = _robotPlace == RobotPlace.BesideHead ? transform.right * (Shivers * Mathf.Sin(Time.time * ShiverSpeed)) : Vector3.zero;
        _botController.Jump(_offset + shiver);
    }

    private void MoveLamp()
    {
        _holding = Mathf.MoveTowards(_holding, _hasLamp && _lamp.Light > 0 ? 1 : 0, Time.deltaTime);
        var time = Time.time;
        var swing = new Vector3(LampSwings * Mathf.Sin(time * .93f), LampUp + .012f * Mathf.Sin(time * 1.7f), 0);
        _lamp.transform.localPosition = _lampAtRest + swing * Mathf.SmoothStep(0, 1, _holding);
        if (_isStriking)
            return;

        _shadow.Size = SizeOfLamp;
        _shadow.Lamp = _lamp.Flame;
        _shadow.Light = _lampLight * _lamp.Light;
    }

    /// <summary>What a hand of the player does.</summary>
    private class WavingHand
    {
        private readonly HandMotion _motion;
        private float _up;
        private float _sinceTurn;
        private float _turns;
        private float _way;
        private bool _isHigh;
        private bool _hasCommanded;

        public WavingHand(InteractorHandedness side) => _motion = new HandMotion(side);

        /// <summary>It is up in the air, or goes to and fro.</summary>
        public bool IsWaving => _up > HandUpFor || _turns >= WaveTurns;
        /// <summary>In seconds.</summary>
        public float SinceMoved { get; private set; } = MovedLately;

        /// <summary>It is above their head. Every time that it goes up counts once, also when the storm needed a moment before it could obey.</summary>
        public bool Commands()
        {
            if (!_isHigh || _hasCommanded)
                return false;

            _hasCommanded = true;
            return true;
        }

        public void Read(Transform eyes)
        {
            _motion.Read();
            var height = _motion.IsSeen ? _motion.Palm.position.y - eyes.position.y : -1;
            _up = height > HandUp ? _up + Time.deltaTime : 0;
            _isHigh = height > HandAboveHead;
            _hasCommanded &= _isHigh;
            SinceMoved = _motion.IsSeen && _motion.Velocity.magnitude > MovingHand ? 0 : SinceMoved + Time.deltaTime;

            _sinceTurn += Time.deltaTime;
            if (_sinceTurn > LongestTurn)
                _turns = 0;
            var aside = Vector3.Dot(_motion.Velocity, eyes.right);
            if (height < ChestHigh || Mathf.Abs(aside) < WaveSpeed || Mathf.Sign(aside) == _way)
                return;

            (_way, _sinceTurn) = (Mathf.Sign(aside), 0);
            _turns++;
        }
    }
}
