using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The edge of a ring of Saturn, where a small moon pulls a wave through the ice. The player takes a surfboard, the deck lets them go, and they surf behind that
/// moon: over the top of the wave, through a tunnel, past the moon itself and off the wave again. They lean to steer, and hold their hand in the ice. Nobody
/// can fall. The ride goes with its own music and ends on the last chord.
/// </summary>
public class RingSurfView : SightView
{
    // The last part of the names of the lines
    private const string WaveMoment = "Wave";
    private const string HandMoment = "Hand";
    private const string TunnelMoment = "Tunnel";
    private const string MoonMoment = "Moon";
    private const string AgainMoment = "Again";

    // In seconds of the ride. That goes with the music, see SurfRide
    private const float RailTime = 1.3f;
    private const float BoardLeaves = .5f;
    private const float BoardArrives = 3.1f;
    private const float RobotLeaves = 3.4f;
    private const float RobotArrives = 6.4f;
    private const float TouchTime = 7.9f;
    private const float WaveLineTime = 8.6f;
    private const float HandLineTime = 27.6f;
    private const float TunnelLineTime = 32.8f;
    private const float MoonLineTime = 43.6f;
    private const float TakeOffTime = 48.97f;
    private const float RobotGoesBack = 53;
    // In between, the deck is out of sight
    private const float DeckIsGone = 10;
    private const float DeckComesBack = 48.5f;
    private const float LastChord = 57.27f;
    private const float RailComesBack = 57.9f;
    /// <summary>The chord has faded out, so the music of the planet can come back.</summary>
    private const float SilenceTime = 60;
    private const float BoardIsBack = 61.5f;

    private const float WonderTime = 6;
    /// <summary>Somebody who comes back first gets time to look around.</summary>
    private const float GreetAfter = 2.5f;

    // In metres
    private const float DeckHeight = .95f;
    /// <summary>From the feet on the board to the ice under it.</summary>
    private const float BoardHeight = .1f;
    private const float HighestOnWave = 1.35f;
    private const float LowestOnWave = 8;
    /// <summary>How far somebody can steer up or down the wave.</summary>
    private const float SteeringRoom = 2.7f;
    /// <summary>Halfway up the wave, for somebody who steers.</summary>
    private const float OwnWay = 3.3f;
    /// <summary>A lean from here on is steering, and after that the board goes on by itself again in so many seconds.</summary>
    private const float Steers = .2f;
    private const float ForgetTime = 7;

    // For somebody who stops halfway: per second
    private const float SettleSpeed = 5;
    private const float SlowDown = 7;

    // Of the robot on its own board: ahead of the player, and so far up the wave that it is as high as their eyes. In metres, from its backpack
    private const float RobotAhead = 1.4f;
    private const float RobotUpTheWave = 1.2f;
    private const float RobotHighest = .95f;
    private const float RobotHeight = .18f;
    private static readonly Vector3 UnderRobot = new(0, -.066f, .01f);
    /// <summary>On the steep wall of the wave its board tilts further than that of the player. In degrees.</summary>
    private const float RobotTilt = 34;

    // Ice that flies up from the board: how much, from 0 to 1, always and for every metre per second that it goes up or down the wave
    private const float CarvesAlways = .35f;
    private const float CarvesInBend = .5f;
    /// <summary>In metres: the middle of that, ahead of the feet and beside them, and how long it is.</summary>
    private static readonly Vector3 BoardSprays = new(.5f, -.03f, .27f);
    private const float BoardSprayLength = 1.1f;
    private const float HandSprayLength = .12f;
    /// <summary>In metres per second: up along the wave, and only a bit to the player, so nothing flies at their face.</summary>
    private static readonly Vector3 HandSprays = new(-.2f, 1.35f, -.28f);
    /// <summary>Slower than this is still the same bend, in metres per second.</summary>
    private const float SmallBend = .12f;
    /// <summary>Per second, from one side of the board to the other.</summary>
    private const float EdgeSpeed = 4;
    /// <summary>When the board comes down on the ice there is much more for a moment, in seconds.</summary>
    private const float SplashTime = .8f;

    // A hand in the ice, in metres
    private const float HandTouches = .10f;
    private const float HandFeels = .32f;
    private const float HandVibration = .35f;
    // From here to there the hand draws a line, from 0 to 1 of how much it touches the ice
    private const float LineStarts = .25f;
    private const float LineIsClear = .7f;
    // How quickly the ring takes along what flies up: per second. What a hand throws up stays in sight longer
    private const float BoardSprayDrag = 2.4f;
    private const float HandSprayDrag = 1.1f;
    private const float VibrationTime = .06f;
    private const float LandingVibration = .5f;
    private const float LandingVibrationTime = .15f;

    /// <summary>In metres per second. From here on it can make somebody dizzy.</summary>
    private const float FastMovement = 1.2f;
    private const float FastStream = 6;

    // While he talks, the music and the ice are softer. That starts just before his first word, or it drowns
    private const float TalkMusic = .35f;
    private const float TalkIce = .5f;
    private const float SofterBefore = .35f;
    private const float SofterSpeed = 3;
    private const float LouderSpeed = 1.6f;

    [SerializeField]
    private RingWakeView _ring;

    [SerializeField]
    private SurfRide _ride;

    [SerializeField]
    private SurfboardView _board;

    [SerializeField, Tooltip("The robot has a small one of its own")]
    private Transform _robotBoard;

    [SerializeField, Tooltip("Behind the board")]
    private IceSpray _boardSpray;

    [SerializeField, Tooltip("At the left and the right hand")]
    private IceSpray[] _handSprays;

    [Header("Sounds")]
    [SerializeField, Tooltip("Once, for the whole ride")]
    private AudioSource _music;

    [SerializeField, Tooltip("A loop: the ice that streams past")]
    private AudioSource _iceSound;

    [SerializeField, Tooltip("A loop: ice that flies up from the board or a hand")]
    private AudioSource _spraySound;

    [SerializeField, Tooltip("The rail sinks into the floor, or comes back")]
    private AudioSource _railSound;

    [SerializeField, Tooltip("The board comes under the feet")]
    private AudioSource _boardSound;

    [SerializeField, Tooltip("The board comes down on the ice")]
    private AudioSource _splashSound;

    [SerializeField, Tooltip("The board comes down on the deck")]
    private AudioSource _landSound;

    private readonly Spring _across = new(1.8f, .95f);
    private SurfLean _lean;
    /// <summary>The left and the right one.</summary>
    private HandGrip[] _hands;
    private BotController _botController;
    private BotModel _botModel;
    private DialogModel _dialogModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private SlidingDeckView _deck;
    private float _loudestMusic;
    private float _loudestIce;
    private float _loudestSpray;
    private float _loudestSplash;
    /// <summary>From 0 to 1: how much everything is turned down for his voice.</summary>
    private float _softer;
    /// <summary>When he talks next, in seconds of the ride.</summary>
    private float _nextLine;

    /// <summary>In seconds since the player took the board. Below 0 nobody surfs.</summary>
    private float _time = -1;
    private float _speed;
    /// <summary>The moon ahead, how strong its waves are, and how far they curl over.</summary>
    private Vector3 _wake;
    /// <summary>Of the feet above the ring when that is flat, in metres.</summary>
    private float _height = DeckHeight;
    private float _open;
    private float _under;
    private float _deckAhead;
    /// <summary>From 0 to 1: how much the player steers lately.</summary>
    private float _steering;
    private float _robotShare;
    private float _touch;
    /// <summary>From -1 to 1: which side of the board digs into the ice. 1 is the side of the planet.</summary>
    private float _edge = 1;
    /// <summary>From 1 to 0 after the board came down.</summary>
    private float _splash;
    private bool _hasSurfed;

    public override bool IsFinished => _hasSurfed;
    protected override bool KeepsHandsBusy => true;

    /// <summary>In seconds, and below 0 when nobody surfs.</summary>
    public float RideTime => _time;
    /// <summary>How far into the ring the board is, in metres.</summary>
    public float Depth => _across.Value.x;
    public RingWakeView Ring => _ring;

    private bool IsRiding => _time >= 0;
    private bool IsOnIce => _time > TouchTime && _time < TakeOffTime;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogModel = App.Get<DialogModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _lean = new SurfLean();
        _hands = new[] { new HandGrip(), new HandGrip() };
        _deck = Surface.GetComponentInChildren<SlidingDeckView>(true);
        (_loudestMusic, _loudestIce, _loudestSpray, _loudestSplash) = (_music.volume, _iceSound.volume, _spraySound.volume, _splashSound.volume);
        _landmarkModel.OnSetSail += PackUp;
    }

    private void Start()
    {
        Rest();
        // The track is still there, also when the player comes back years later
        var here = Stop.Landmark.Info;
        if (!_landmarkModel.HasVisited(here) && !App.Get<PassportModel>().HasSeen(here))
            return;

        _ring.Track.Remember();
        StartCoroutine(GreetAgain());
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnSetSail -= PackUp;
        LetRobotGo();
        PlayerRig.IsWorldMoving = false;
        // Whoever leaves the planet leaves the deck too
        if (_deck != null && _deck.isActiveAndEnabled)
            _deck.Close();
    }

    protected override bool CanChoose(int choice) => !IsRiding && _under <= .01f;

    /// <summary>The robot sees the track of the last time.</summary>
    private IEnumerator GreetAgain()
    {
        yield return new WaitUntil(() => _landmarkModel.Current == Stop.Landmark && !_landmarkModel.IsSailing);
        yield return new WaitForSeconds(GreetAfter);
        yield return new WaitUntil(() => CanTalk);
        if (!IsRiding)
            Remark(AgainMoment);
    }

    public override IEnumerator Show()
    {
        Begin();
        if (!_hasSurfed)
        {
            yield return SayAt(WaveLineTime, WaveMoment);
            yield return SayAt(HandLineTime, HandMoment);
        }

        yield return SayAt(TunnelLineTime, TunnelMoment);
        if (!_hasSurfed)
            _nextLine = MoonLineTime;
        yield return new WaitUntil(() => _time > MoonLineTime);
        _botController.PointAt(_ring.Moon, WonderTime);
        if (!_hasSurfed)
            yield return Say(MoonMoment);

        yield return new WaitUntil(() => _time > SilenceTime);
        _hasSurfed = true;
        yield return new WaitUntil(() => !IsRiding);
    }

    private IEnumerator SayAt(float time, string moment)
    {
        _nextLine = time;
        yield return new WaitUntil(() => _time > time);
        yield return Say(moment);
    }

    public override void Illustrate(string moment)
    {
        if (moment == SecondMoment)
            _botController.PointAt(_ring.Moon, WonderTime);
    }

    /// <summary>It is dark, so everything can jump back.</summary>
    public override void Restore()
    {
        base.Restore();
        EndRide();
        _hasSurfed = false;
        Rest();
        _deck.Close();
    }

    /// <summary>The deck has to be there to sail away with. The player still sees it come back.</summary>
    private void PackUp(LandmarkView destination)
    {
        // Out of sight it is far away, and it comes back from below
        if (IsRiding && Mathf.Abs(_deckAhead) > 3)
            _deckAhead = 0;
        EndRide();
    }

    private void Begin()
    {
        _time = 0;
        _lean.Begin(PlayerRig.Camera.transform.position);
        _across.Jump(new Vector3(_ring.DepthOfDeck, 0));
        _steering = 0;
        HushMusic(true);
        _softer = 0;
        _music.volume = _loudestMusic;
        _music.Play();
        _railSound.Play();
    }

    private void EndRide()
    {
        if (!IsRiding)
            return;

        _time = -1;
        _music.Stop();
        _ring.Track.Lift();
        HushMusic(false);
        PlayerRig.IsWorldMoving = false;
        LetRobotGo();
    }

    private void LetRobotGo()
    {
        if (_robotShare <= 0)
            return;

        _robotShare = 0;
        _botController.Jump(Vector3.zero);
        _botController.SwitchMotor(true);
        _robotBoard.gameObject.SetActive(false);
    }

    /// <summary>Everything as it is when the player comes here.</summary>
    private void Rest()
    {
        _wake = WakeAt(0);
        _speed = _ride.Speed.Evaluate(0);
        _across.Jump(new Vector3(_ring.DepthOfDeck, 0));
        (_height, _open, _under, _deckAhead) = (DeckHeight, 0, 0, 0);
        _lean.Begin(PlayerRig.Camera.transform.position);
        _boardSpray.Stop();
        foreach (var spray in _handSprays)
            spray.Stop();
        _robotBoard.gameObject.SetActive(false);
    }

    protected override void Update()
    {
        base.Update();
        if (IsRiding)
            Ride();
        else
            Settle();

        _ring.Flow(_speed);
        _ring.Pull(new RingWake(_wake.x, _wake.y, _wake.z));
        if (IsRiding)
            Steer();
        _ring.MoveUnder(Depth, _height, IsRiding ? _ride.OnIce.Evaluate(_time) * _under : 0);
        _ring.MoveShell(PlayerRig.Camera.transform.position, IsRiding);
        if (IsOnIce)
            _ring.DrawTrack(Depth);
        MoveDeck();
        MoveBoard();
        MoveRobot();
        TouchIce();
        Sound();
    }

    private Vector3 WakeAt(float time) => new(_ride.MoonAhead.Evaluate(time), _ride.Strength.Evaluate(time), _ride.Curl.Evaluate(time));

    // --- The ride ---

    private void Ride()
    {
        _guideController.GiveTime();
        if (IsReading)
        {
            // Everything holds its breath, and so does the music
            _music.Pause();
            _speed = Mathf.MoveTowards(_speed, 0, SlowDown * Time.deltaTime);
            return;
        }

        _music.UnPause();
        var before = _time;
        _time += Time.deltaTime;
        _wake = WakeAt(_time);
        _speed = Mathf.MoveTowards(_speed, _ride.Speed.Evaluate(_time), SlowDown * Time.deltaTime);
        _open = _time < RailComesBack ? Mathf.Clamp01(_time / RailTime) : 1 - Mathf.Clamp01((_time - RailComesBack) / RailTime);
        _under = Part(BoardLeaves, BoardArrives) * (1 - Part(RailComesBack, BoardIsBack));
        _deckAhead = _ride.DeckAhead.Evaluate(_time);

        bool Passes(float moment) => before < moment && _time >= moment;
        if (Passes(BoardArrives))
            Land(_boardSound, LandingVibration / 2);
        _splash = Mathf.MoveTowards(_splash, 0, Time.deltaTime / SplashTime);
        if (Passes(TouchTime) || Passes(TakeOffTime))
        {
            _splash = 1;
            Land(_splashSound, LandingVibration);
        }

        if (Passes(TakeOffTime))
            _ring.Track.Lift();
        if (Passes(LastChord))
            Land(_landSound, LandingVibration);
        if (Passes(RailComesBack))
            _railSound.Play();
        if (Passes(SilenceTime))
            HushMusic(false);
        if (_time > BoardIsBack)
            EndRide();
        PlayerRig.IsWorldMoving = IsRiding && _speed > FastMovement;
    }

    /// <summary>From 0 to 1, slowly at both ends.</summary>
    private float Part(float from, float to) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, _time));

    private static void Land(AudioSource sound, float strength)
    {
        sound.Play();
        App.Get<PlayerRig>().Vibrate(strength, LandingVibrationTime);
    }

    /// <summary>Nobody surfs. After a ride that stopped halfway everything still has to go back to its place.</summary>
    private void Settle()
    {
        var step = Smoothing.Step(SettleSpeed);
        _wake = Vector3.Lerp(_wake, WakeAt(0), step);
        _speed = Mathf.Lerp(_speed, _ride.Speed.Evaluate(0), step);
        _across.Jump(Vector3.Lerp(_across.Value, new Vector3(_ring.DepthOfDeck, 0), step));
        _height = Mathf.Lerp(_height, DeckHeight, step);
        _open = Mathf.MoveTowards(_open, 0, Time.deltaTime / RailTime);
        _under = Mathf.MoveTowards(_under, 0, Time.deltaTime);
        _deckAhead = Mathf.Lerp(_deckAhead, 0, step);
    }

    /// <summary>The player leans to the planet to go up the wave, and the other way to go down. Who does nothing gets a nice ride too.</summary>
    private void Steer()
    {
        _lean.Read(PlayerRig.Camera.transform.position, _ring.transform.forward, _touch < .1f);
        var lean = IsReading ? 0 : _lean.Value;
        var freedom = _ride.Freedom.Evaluate(_time);
        _steering = Mathf.MoveTowards(_steering, Mathf.Abs(lean) > Steers ? 1 : 0, Time.deltaTime / (Mathf.Abs(lean) > Steers ? 1 : ForgetTime));
        var goal = Mathf.Lerp(_ride.Depth.Evaluate(_time), OwnWay, _steering * freedom * .7f) - lean * SteeringRoom * freedom;
        if (freedom > 0)
            goal = Mathf.Clamp(goal, HighestOnWave, LowestOnWave);
        if (!IsReading)
            _across.Move(new Vector3(goal, 0), Time.deltaTime);
        var onIce = _ring.Wake.PlaceOf(0, Depth).y + BoardHeight;
        _height = Mathf.Lerp(DeckHeight, onIce, _ride.OnIce.Evaluate(_time)) + _ride.Jump.Evaluate(_time);
    }

    // --- What goes along ---

    private void MoveDeck()
    {
        _deck.Open(_open);
        // It stays where it is beside the gap, and the player goes away from it
        var isInSight = _time is < DeckIsGone or > DeckComesBack;
        _deck.Slide(_ring.Moved + _ring.transform.right * _deckAhead, isInSight);
    }

    private void MoveBoard()
    {
        var feet = IsRiding ? _lean.Middle : PlayerRig.Camera.transform.position;
        feet.y = Surface.transform.position.y + .015f;
        var onIce = IsRiding ? _ride.OnIce.Evaluate(_time) : 0;
        var slope = _ring.Wake.SlopeAt(Depth) * onIce;
        var turn = -_across.Speed.x / FastStream * 1.6f;
        _board.Move(feet, _ring.transform, _under, new Vector2(slope.x, -slope.y), turn, _speed * onIce);

        // Out of the side that digs into the ice. On its way to the other side the board lies flat for a moment
        if (Mathf.Abs(_across.Speed.x) > SmallBend)
            _edge = Mathf.MoveTowards(_edge, Mathf.Sign(_across.Speed.x), EdgeSpeed * Time.deltaTime);
        var carving = Mathf.Max(CarvesAlways + Mathf.Abs(_across.Speed.x) * CarvesInBend, _splash) * Mathf.Abs(_edge);
        carving = IsRiding ? Mathf.Clamp01(carving) * onIce * Mathf.Clamp01(_speed / FastStream) : 0;
        var way = new Vector3(-.5f, 1.2f + .9f * carving + .7f * _splash, _edge * (.7f + carving));
        var place = feet + _ring.transform.TransformVector(Vector3.Scale(BoardSprays, new Vector3(1, 1, _edge)));
        _boardSpray.Show(place, way, BoardSprayLength, carving, 1, _speed, BoardSprayDrag);
    }

    /// <summary>It has its own place beside the player, so this is only how far it is from there.</summary>
    private void MoveRobot()
    {
        if (!IsRiding)
        {
            LetRobotGo();
            return;
        }

        var goal = IsReading ? 0 : Part(RobotLeaves, RobotArrives) * (1 - Part(RobotGoesBack, LastChord));
        var share = Mathf.MoveTowards(_robotShare, goal, Time.deltaTime * 1.5f);
        if (share > 0 != _robotShare > 0)
        {
            _botController.SwitchMotor(share <= 0);
            _robotBoard.gameObject.SetActive(share > 0);
        }

        _robotShare = share;
        if (_botModel.Backpack == null)
            return;

        var home = _botModel.Backpack.position - _botModel.Jumped;
        var depth = Mathf.Max(RobotHighest, Depth - RobotUpTheWave);
        var place = _ring.PlaceOf(RobotAhead, depth) + Vector3.up * (RobotHeight + _ride.Jump.Evaluate(_time));
        _botController.Jump((place - home) * share);
        var back = _botModel.Backpack;
        var tilt = Mathf.Clamp(Mathf.Atan(_ring.Wake.SlopeAt(depth).y) * Mathf.Rad2Deg, -RobotTilt, RobotTilt) * _ride.OnIce.Evaluate(_time);
        _robotBoard.SetPositionAndRotation(back.TransformPoint(UnderRobot), _ring.transform.rotation * Quaternion.Euler(tilt, 0, 0));
        _robotBoard.localScale = Vector3.one * Mathf.Max(.01f, Mathf.InverseLerp(0, .4f, share));
    }

    // --- Hands and sounds ---

    private void TouchIce()
    {
        _touch = 0;
        var touched = Vector3.zero;
        for (var i = 0; i < _handSprays.Length; i++)
        {
            var side = i == 0 ? InteractorHandedness.Left : InteractorHandedness.Right;
            var amount = 0f;
            var ice = Vector3.zero;
            if (IsOnIce && !IsReading && _hands[i].Read(side))
                amount = Mathf.InverseLerp(HandFeels, HandTouches, _ring.DistanceTo(_hands[i].Palm.position, out ice));
            _handSprays[i].Show(ice, HandSprays, HandSprayLength, amount, 1, _speed, HandSprayDrag);
            if (amount > _touch)
                (_touch, touched) = (amount, ice);
            if (amount <= .1f)
                continue;

            var pointer = PlayerRig.PointerOf(side);
            if (pointer != null)
                pointer.Vibrate(HandVibration * amount, VibrationTime);
        }

        if (!IsOnIce)
            _ring.LiftHand();
        else if (_touch > 0)
            _ring.DrawHand(touched, Mathf.InverseLerp(LineStarts, LineIsClear, _touch));
        else
            _ring.DrawHand(PlayerRig.Camera.transform.position, 0);
    }

    private void Sound()
    {
        var isTalking = _dialogModel.IsVoiceHeard || (_time > _nextLine - SofterBefore && _time < _nextLine);
        _softer = Mathf.MoveTowards(_softer, isTalking ? 1 : 0, (isTalking ? SofterSpeed : LouderSpeed) * Time.deltaTime);
        var onIce = IsRiding && !IsReading ? _ride.OnIce.Evaluate(_time) * Mathf.Clamp01(_speed / FastStream) : 0;
        var ice = Mathf.Lerp(1, TalkIce, _softer);
        var carving = Mathf.Clamp01(Mathf.Abs(_across.Speed.x) / 2.2f + _touch * .8f);
        Loop(_iceSound, _loudestIce * onIce * ice);
        Loop(_spraySound, _loudestSpray * onIce * carving * ice);
        // The splash of the landing goes on for a long time
        _splashSound.volume = _loudestSplash * ice;
        _music.volume = _loudestMusic * Mathf.Lerp(1, TalkMusic, _softer);
    }

    private static void Loop(AudioSource sound, float volume)
    {
        sound.volume = Mathf.Lerp(sound.volume, volume, Smoothing.Step(6));
        if (sound.volume > .004f && !sound.isPlaying)
            sound.Play();
        else if (sound.volume <= .004f && sound.isPlaying)
            sound.Stop();
    }
}
