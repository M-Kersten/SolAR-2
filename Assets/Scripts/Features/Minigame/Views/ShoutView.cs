using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The game "Can you hear me?", in the middle of what Voyager 2 tells at Neptune. In the first game the player listened to
/// somebody far away, and now they are the one who calls. The only ear of the real Voyager 2 that still works hears just one
/// note, and that note changes when it gets a bit colder. So people on Earth slide a tone up and down until Voyager answers.
/// Here the player does that with a ship's horn: they slide the handle of a pipe to where Voyager lights up, and hold still.
/// Who doesn't point can look at the handle, and when nobody does anything, the horn finds the note on its own.
/// </summary>
public class ShoutView : StoryGameView
{
    // Names of the lines in the settings of the game
    private const string TooSoftLine = "TooSoft";
    private const string SlideLine = "Slide";
    private const string LightLine = "Light";
    private const string LowLine = "Low";
    private const string HighLine = "High";

    // Moods of Voyager
    private const string Listening = "Pardon";
    private const string Startled = "Surprised";
    private const string Proud = "Happy";

    // In seconds
    private const float RightDuration = .9f;
    /// <summary>The same while the robot still talks, because the player has to hear what he says.</summary>
    private const float RightDurationInTalk = 2;
    /// <summary>Who stays somewhere else for this long wants to know how that sounds.</summary>
    private const float WrongDuration = 2.1f;
    private const float RemindsAfter = 7;
    private const float LongestWait = 15;
    private const float HeardDuration = 1.3f;
    private const float BlownAwayAfter = .24f;
    private const float BlownAwayDuration = 1.9f;
    /// <summary>The part of that in which the wind takes it along.</summary>
    private const float BlownAwayRise = .24f;
    private const float BeamsBackAfter = .4f;

    // In half notes
    /// <summary>The light starts to glow from here, and gets brighter.</summary>
    private const float HeardWithin = 7;
    /// <summary>This close, the handle goes to the right place by itself, and there it sticks a bit.</summary>
    private const float CaughtWithin = 1.35f;
    private const float LetGoAfter = 2.2f;
    private const float CaughtWithinWithHelp = 3;
    private const float LetGoAfterWithHelp = 4;
    /// <summary>From here the robot sees the light too.</summary>
    private const float SeenWithin = 2.6f;
    /// <summary>A hand is never quite still.</summary>
    private const float Trembling = .9f;
    /// <summary>In a second, when the horn does it on its own.</summary>
    private const float SpeedAlone = 3.2f;

    /// <summary>After this many wrong calls the handle is drawn to the right place from further away.</summary>
    private const int HelpsAfter = 2;

    // In degrees
    private const float HandReach = 35;
    private const float RingAroundHandle = 1.9f;

    // How clear that ring is
    private const float RingWhenWaiting = .9f;
    private const float RingWhenUsed = .4f;
    private const float RingSpeed = 5;

    /// <summary>In metres. A hand this close to the pipe slides the handle itself, and doesn't point at it.</summary>
    private const float TouchDistance = .22f;
    /// <summary>In half notes. And that hand is not far above or below the pipe.</summary>
    private const float TouchMargin = 4;
    /// <summary>In half notes too. A hand in somebody's lap points further down than this.</summary>
    private const float PointMargin = 7;
    /// <summary>Who moves less than this many half notes doesn't slide, so after a while they get help.</summary>
    private const float RealSlide = 2;

    // Of the horn, from 0 to 1
    private const float CallVolume = .52f;
    private const float WrongVolume = .33f;
    /// <summary>For each of the three pipes. Together they are louder than one.</summary>
    private const float ShoutVolume = .55f;
    /// <summary>A wrong call flies past Voyager. For every metre.</summary>
    private const float Beside = .16f;

    // For controllers: a small tick for every half note, stronger when that is closer to the right one
    private const float WeakTick = .05f;
    private const float StrongTick = .32f;
    private const float TickDuration = .018f;
    private const float CaughtStrength = .55f;
    private const float CaughtDuration = .08f;
    private const float CallStrength = .6f;
    private const float ShoutStrength = 1;
    private const float CallDuration = 1.2f;

    /// <summary>How far three pipes at once blow the robot away, in metres.</summary>
    private const float BlownAway = .3f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("Voyager is far away, and the robot calls it without a horn")]
    private StoryLine[] _withoutHorn;

    [SerializeField, Tooltip("One for each pipe, from low to high. After the last one all pipes call at once")]
    private Round[] _rounds;

    [SerializeField, Tooltip("For who does it again later: one of the pipes, and in metres how far away Voyager is then")]
    private float _distanceAgain = 14;

    [SerializeField, Tooltip("In degrees: how far it looks away from the player then")]
    private float _turnedAgain = 180;

    [SerializeField]
    private HornView _horn;

    [SerializeField]
    private FarGuestView _far;

    [SerializeField]
    private DrawnRingView _ring;

    [SerializeField, Tooltip("On the other side of the horn than Voyager. In degrees to the right of the middle of the place")]
    private float _robotAngle = 4;

    [SerializeField, Tooltip("The handle clicks into the right place")]
    private AudioSource _caughtSound;

    private BotController _botController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private SkyPointer _pointer;
    private StoryReader _story;
    private SpacecraftView _guest;
    /// <summary>What has the handle. Null when that is the head, or nobody.</summary>
    private NearFarInteractor _hand;
    private bool _isPlaying;
    /// <summary>The robot has told what the light of Voyager means.</summary>
    private bool _hasToldLight;

    // From 0 to 1: how long the player already holds still, and how clear the ring is
    private float _held;
    private float _ringStrength;
    /// <summary>In half notes: where the hand came to rest.</summary>
    private float _rested;
    /// <summary>The handle is in the right place.</summary>
    private bool _isCaught;
    /// <summary>It already called here, so first the handle has to move.</summary>
    private bool _hasCalled;
    private int _tick;
    private float _lastUsed;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _pointer = new SkyPointer();
        _story = new StoryReader(_game, null);
    }

    /// <summary>The passport can open at any moment, also while the horn calls.</summary>
    private void Update()
    {
        if (_isPlaying)
            ShowBeams();
    }

    /// <summary>For a player who leaves in the middle of it.</summary>
    private void OnDisable()
    {
        if (!_isPlaying)
            return;

        _horn.Hide();
        _far.StayHome();
        _botController.Jump(Vector3.zero);
        _botController.CloseEyes(false);
        Stop();
    }

    public override IEnumerator Play(SpacecraftView guest)
    {
        Begin(guest);
        _minigameController.MoveRobot(_robotAngle);
        yield return _far.FlyTo(_rounds[0].Distance, _rounds[0].Turned);
        yield return _story.Tell(guest, _withoutHorn);
        _minigameController.Tell(_game, TooSoftLine);
        yield return _horn.Bring();
        yield return _minigameController.WaitForLine();
        _minigameController.Tell(_game, SlideLine);
        for (var i = 0; i < _rounds.Length; i++)
        {
            yield return Find(_horn.Pipes[i], _rounds[i].Note);
            if (i == _rounds.Length - 1)
                break;

            yield return Call(_horn.Pipes[i]);
            yield return _story.Tell(guest, _rounds[i].Answer);
            _far.Hearing = 0;
            // It comes closer while the robot tells about the next note
            StartCoroutine(_far.FlyTo(_rounds[i + 1].Distance, _rounds[i + 1].Turned));
            yield return _story.Tell(guest, _rounds[i].Next);
        }

        StartCoroutine(BlowRobotAway());
        yield return Call(_horn.Pipes.ToArray());
        yield return ComeBack();
    }

    /// <summary>One note, for who points at Voyager later.</summary>
    public override IEnumerator PlayAgain(SpacecraftView guest)
    {
        // Who slides the handle points at a lot of other things, and none of those may ask for attention
        _minigameController.Begin(_game);
        Begin(guest);
        _hasToldLight = true;
        _minigameController.MoveRobot(_robotAngle);
        StartCoroutine(_horn.Bring());
        yield return _far.FlyTo(_distanceAgain, _turnedAgain);
        guest.Feel(Listening);
        var number = UnityEngine.Random.Range(0, _rounds.Length);
        yield return Find(_horn.Pipes[number], _rounds[number].Note);
        yield return Call(_horn.Pipes[number]);
        yield return ComeBack();
        _minigameController.End();
    }

    private void Begin(SpacecraftView guest)
    {
        _guest = guest;
        _isPlaying = true;
        guest.Feel(Listening);
        // It was quiet for two weeks. Now there is only the wind
        PlayMusic(0);
    }

    private IEnumerator ComeBack()
    {
        _guest.Feel(Proud);
        PlayMusic(_game.MusicVolume);
        yield return _far.ComeHome();
        _horn.PutAway();
        Stop();
    }

    /// <summary>It is always the same music, so it only gets softer or louder.</summary>
    private void PlayMusic(float volume) => _minigameController.PlayMusic(_planetModel.CurrentPlanetInfo.Music, volume);

    private void Stop()
    {
        _isPlaying = false;
        _hand = null;
        _far.Hearing = 0;
        _ring.Hide();
        if (!_playerRig.HasBeams)
            _playerRig.ShowBeams(true);
    }

    // --- Looking for the note ---

    /// <summary>The player slides the handle until Voyager hears it, and holds still there.</summary>
    /// <param name="right">The note that Voyager hears now</param>
    private IEnumerator Find(HornPipeView pipe, float right)
    {
        var (quiet, alone, wrongCalls, hasReminded) = (0f, 0f, 0, false);
        float? slidTo = null;
        _held = _ringStrength = 0;
        _rested = _tick = 0;
        _isCaught = false;
        _hasCalled = true;
        while (_held < 1 || !_isCaught)
        {
            yield return null;
            if (_menuModel.IsOpen)
            {
                Slide(pipe, null, right, false);
                _ring.Hide();
                continue;
            }

            var wanted = WantedNote(pipe);
            if (wanted != null)
                _lastUsed = Time.time;
            // A hand that doesn't move needs help just as much as no hand at all
            if (wanted is { } note && (slidTo == null || Mathf.Abs(note - slidTo.Value) > RealSlide))
                (quiet, slidTo) = (0, note);
            else if (!_minigameController.IsTalking)
                quiet += Time.deltaTime;

            alone = quiet > LongestWait ? Mathf.MoveTowards(alone, right, SpeedAlone * Time.deltaTime) : pipe.Note;
            Slide(pipe, quiet > LongestWait ? alone : wanted, right, wrongCalls >= HelpsAfter);
            ShowRing(pipe);
            if (quiet > RemindsAfter && !hasReminded)
            {
                hasReminded = true;
                _botController.PointAt(pipe.transform, RemindsAfter);
                _minigameController.Tell(_game, SlideLine);
            }

            if (_held < 1 || _isCaught)
                continue;

            wrongCalls++;
            yield return CallWrong(pipe, right);
        }

        pipe.IsHumming = false;
        _ring.Hide();
    }

    /// <summary>Where the player wants the handle, in half notes. Null when they are busy with something else.</summary>
    private float? WantedNote(HornPipeView pipe)
    {
        foreach (var side in Hands)
        {
            var pointer = _playerRig.PointerOf(side);
            if (pointer == null || pipe.DistanceTo(pointer.HandOrigin().position) > TouchDistance)
                continue;

            if (InPipe(pipe.NoteBeside(pointer.HandOrigin().position), TouchMargin) is not { } note)
                continue;

            _hand = pointer;
            return note;
        }

        // A hand that rests points somewhere too. Then it is about where the player looks
        return PointedNote(pipe, HandReach) ?? PointedNote(pipe, 0);
    }

    /// <param name="handReach">In degrees from the handle. 0 for only their eyes</param>
    private float? PointedNote(HornPipeView pipe, float handReach)
    {
        _pointer.AimAt(pipe.Handle, handReach);
        _hand = _pointer.Hand;
        return _pointer.Direction is { } direction ? InPipe(pipe.NoteAlong(_pointer.Origin, direction), PointMargin) : null;
    }

    /// <summary>The highest or the lowest note for who is a bit above or below the pipe. Null further away.</summary>
    private static float? InPipe(float note, float margin)
    {
        var isInPipe = note > -margin && note < HornPipeView.Range + margin;
        return isInPipe ? Mathf.Clamp(note, 0, HornPipeView.Range) : null;
    }

    /// <summary>For every frame. Close to the right note the handle goes there by itself, and Voyager lights up.</summary>
    /// <param name="wanted">In half notes. Null when nobody has the handle</param>
    private void Slide(HornPipeView pipe, float? wanted, float right, bool isHelped)
    {
        var wasCaught = _isCaught;
        pipe.IsHumming = wanted != null;
        _isCaught = false;
        if (wanted is not { } note)
        {
            _held = 0;
            _far.Hearing = 0;
            return;
        }

        var within = isHelped ? wasCaught ? LetGoAfterWithHelp : CaughtWithinWithHelp : wasCaught ? LetGoAfter : CaughtWithin;
        _isCaught = Mathf.Abs(note - right) < within;
        if (_isCaught != wasCaught || !_isCaught && Mathf.Abs(note - _rested) > Trembling)
        {
            _held = 0;
            _rested = note;
            _hasCalled = false;
        }

        var isTalking = _minigameController.IsTalking;
        // Nobody wants to hear that it is wrong before they know what to do
        if (!_isCaught && isTalking)
            _held = 0;

        if (_isCaught && !wasCaught)
        {
            _caughtSound.Play();
            Vibrate(CaughtStrength, CaughtDuration);
        }

        pipe.Slide(_isCaught ? right : note);
        var near = Mathf.Clamp01(1 - Mathf.Abs(pipe.Note - right) / HeardWithin);
        _far.Hearing = near * near;
        Tick(pipe, near);
        if (!_hasToldLight && !isTalking && Mathf.Abs(pipe.Note - right) < SeenWithin)
            TellAboutLight();

        var duration = !_isCaught ? WrongDuration : _minigameController.IsTalking ? RightDurationInTalk : RightDuration;
        if (_isCaught || !_hasCalled)
            _held += Time.deltaTime / duration;
    }

    private void Tick(HornPipeView pipe, float near)
    {
        var tick = Mathf.RoundToInt(pipe.Note);
        if (tick == _tick)
            return;

        _tick = tick;
        Vibrate(Mathf.Lerp(WeakTick, StrongTick, near * near), TickDuration);
    }

    private void TellAboutLight()
    {
        _hasToldLight = true;
        _minigameController.Tell(_game, LightLine);
    }

    private void Vibrate(float strength, float duration)
    {
        if (_hand != null)
            _hand.Vibrate(strength, duration);
    }

    private void ShowRing(HornPipeView pipe)
    {
        var goal = pipe.IsHumming ? RingWhenUsed : RingWhenWaiting;
        _ringStrength = Mathf.Lerp(_ringStrength, goal, Smoothing.Step(RingSpeed));
        _ring.Show(pipe.Handle, RingAroundHandle, _ringStrength, 1, _hasCalled && !_isCaught ? 0 : _held);
    }

    /// <summary>Who has the handle sees where they point: that is where it is. In the menu they need their beams.</summary>
    private void ShowBeams()
    {
        var isNeeded = _menuModel.IsOpen || Time.time > _lastUsed + BeamsBackAfter;
        if (_playerRig.HasBeams != isNeeded)
            _playerRig.ShowBeams(isNeeded);
    }

    // --- Calling ---

    /// <summary>The sound flies to Voyager, and Voyager lights up when it is there.</summary>
    private IEnumerator Call(params HornPipeView[] pipes)
    {
        var isShout = pipes.Length > 1;
        yield return _horn.LetWindIn();
        _playerRig.Vibrate(isShout ? ShoutStrength : CallStrength, CallDuration);
        _far.Hearing = 0;
        yield return _horn.Call(_far.Place, isShout ? ShoutVolume : CallVolume, pipes);
        _far.Hearing = 1;
        _guest.Feel(Startled);
        // The ring of cloud flies right through it
        _guest.Nudge(_far.Place - _playerRig.Camera.transform.position);
        yield return new WaitForSeconds(HeardDuration);
    }

    /// <summary>Voyager doesn't hear this one. The robot knows who does.</summary>
    private IEnumerator CallWrong(HornPipeView pipe, float right)
    {
        pipe.IsHumming = false;
        _far.Hearing = 0;
        _ring.Hide();
        yield return _horn.LetWindIn();
        _playerRig.Vibrate(CallStrength / 2, CallDuration / 2);
        yield return _horn.Call(_far.Place + Vector3.up * (_far.Distance * Beside), WrongVolume, pipe);
        _minigameController.Tell(_game, pipe.Note < right ? LowLine : HighLine);
        _held = 0;
        _rested = pipe.Note;
        _hasCalled = true;
    }

    /// <summary>With three pipes at once there is a lot of wind on the deck.</summary>
    private IEnumerator BlowRobotAway()
    {
        yield return new WaitForSeconds(BlownAwayAfter);
        // To the left, and a bit towards the player
        var toHorn = _playerRig.FlatDirectionTo(_horn.transform.position);
        var away = (-.3f * toHorn - Vector3.Cross(Vector3.up, toHorn)).normalized;
        _botController.CloseEyes(true);
        for (var time = 0f; time < BlownAwayDuration; time += Time.deltaTime)
        {
            var part = time / BlownAwayDuration;
            _botController.Jump(away * (BlownAway * Smoothing.Push(part, BlownAwayRise)));
            yield return null;
        }

        _botController.Jump(Vector3.zero);
        _botController.CloseEyes(false);
    }

    /// <summary>One note that Voyager hears.</summary>
    [Serializable]
    private class Round
    {
        [Tooltip("In half notes above the lowest one of a pipe")]
        public float Note;
        [Tooltip("In metres: how far away Voyager is")]
        public float Distance;
        [Tooltip("In degrees: how far it looks away from the player. 180 when it only shows its back")]
        public float Turned;
        [Tooltip("What Voyager says when it has heard this note")]
        public StoryLine[] Answer;
        [Tooltip("What the robot says while Voyager comes closer")]
        public StoryLine[] Next;
    }
}
