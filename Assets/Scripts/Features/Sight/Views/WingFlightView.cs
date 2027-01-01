using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Titan, a moon with thick air where everything weighs little. The robot has put on wings, and the arms of the player move them. After a few strokes it takes
/// off, and it flies around the spacecraft that has been standing there since 2005. Then it starts to rain.
/// </summary>
public class WingFlightView : SightView
{
    // The last part of the names of the lines
    private const string FlyMoment = "Fly";
    private const string FactMoment = "Fact";
    private const string RainMoment = "Rain";

    // In seconds
    /// <summary>After the deck has arrived. It is just when the robot starts to tell about them.</summary>
    private const float WingsAfter = 2.4f;
    /// <summary>Two strokes in this time are flapping, and one is an arm that goes down.</summary>
    private const float StrokesWithin = 2.6f;
    private const float NextExample = 6;
    /// <summary>When the player stops, the robot goes on by itself.</summary>
    private const float Patience = 1.4f;
    private const float PointingTime = 7;

    // How the robot flaps by itself: in strokes per second, and from 0 to 1
    private const float OwnRhythm = .95f;
    private const float OwnHeight = .75f;
    private const float OwnForce = .55f;
    private const int StrokesOfExample = 2;

    // Along its way, in metres per second
    private const float SlowFlight = .6f;
    private const float FastFlight = 2.1f;
    private const float SpeedingUp = 1.5f;
    /// <summary>It lands softly: its speed for every metre that is left.</summary>
    private const float Braking = 1.1f;
    private const float SlowestLanding = .28f;
    private const float WayBackSpeed = 4;
    /// <summary>What a second of the hardest pressing adds, and which part of that is left after a second.</summary>
    private const float PushOfForce = 2.7f;
    private const float PushLeft = .62f;
    private const float FirstPush = .35f;
    private const float RiseOfForce = 4.2f;

    // As a part of the whole way
    private const float SaysItAt = .12f;
    private const float LooksBackAt = .86f;
    private const float LooksAhead = .07f;
    private const float SmallStep = .002f;

    /// <summary>Per second, from the arms of the player to the robot itself.</summary>
    private const float ChangeSpeed = 4;
    private const float SwingSpeed = 6;
    /// <summary>The wing on the left of the player goes along with their left arm, also when the robot turns around.</summary>
    private const float TurnedAround = .4f;
    private const float DeepestFlap = .82f;
    private const float HighestFlap = 1.08f;
    private const float StrokeVibration = .3f;
    private const float VibrationDuration = .05f;

    [SerializeField]
    private RobotWings _wings;

    [SerializeField, Tooltip("Where it flies, one after the other. It starts and ends at its own place")]
    private Transform[] _way;

    [SerializeField, Tooltip("The spacecraft on the ground")]
    private Transform _probe;

    [SerializeField]
    private MethaneRainView _rain;

    [SerializeField]
    private AudioSource _unfoldSound;

    [SerializeField]
    private AudioSource _flapSound;

    private readonly Spring _rise = new(5.5f, .75f);
    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private (FlappingArm Left, FlappingArm Right) _arms;
    /// <summary>What it looks at while it flies.</summary>
    private Transform _ahead;
    private Vector3 _home;
    private Vector3 _offset;
    /// <summary>From 0 to 1: how fast it flies because of the last strokes.</summary>
    private float _push;
    /// <summary>From the arms of the player to the robot itself, from 0 to 1.</summary>
    private float _ownShare = 1;
    private float _ownSwing;
    private float _ownRhythm;
    private float _strokesLeft;
    private float _sinceDocked;
    private float _sinceStroke = StrokesWithin;
    private float _sinceExample;
    private int _flights;
    private bool _isDocked;
    private bool _isFlying;

    public override string FirstMoment => RainMoment;
    protected override bool KeepsHandsBusy => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _arms = (new FlappingArm(InteractorHandedness.Left), new FlappingArm(InteractorHandedness.Right));
        _ahead = new GameObject("Ahead").transform;
        _ahead.SetParent(transform, false);
        _wings.gameObject.SetActive(false);
        _landmarkModel.OnDocked += Arrive;
        _landmarkModel.OnSetSail += PackUp;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnDocked -= Arrive;
        _landmarkModel.OnSetSail -= PackUp;
        _botController.Jump(Vector3.zero);
        _botController.SwitchMotor(true);
        // They hang on the robot, and that travels on
        if (_wings != null)
            Destroy(_wings.gameObject);
    }

    private void Arrive() => (_isDocked, _sinceDocked) = (_landmarkModel.Current == Stop.Landmark, 0);

    /// <summary>The deck sails away, and the wings go back into the backpack.</summary>
    private void PackUp(LandmarkView destination)
    {
        _isDocked = false;
        _wings.TakeOff();
        Land();
    }

    public override IEnumerator Show()
    {
        yield return Fly();
        if (_flights++ == 0)
            yield return Say(FactMoment);
    }

    public override void Illustrate(string moment)
    {
        if (moment == RainMoment)
            _rain.Begin();
        else if (moment == SecondMoment)
            _botController.PointAt(_probe, PointingTime);
    }

    public override void Restore()
    {
        base.Restore();
        Land();
        _rain.Stop();
    }

    protected override void Update()
    {
        base.Update();
        _sinceDocked += Time.deltaTime;
        if (_isDocked && !_wings.IsWorn && _sinceDocked > WingsAfter)
        {
            _wings.PutOn(_botModel.Backpack);
            _unfoldSound.transform.position = _botModel.Backpack.position;
            _unfoldSound.Play();
        }

        if (_wings.IsWorn)
            Flap();
        if (!_isFlying)
            _offset = Vector3.MoveTowards(_offset, Vector3.zero, WayBackSpeed * Time.deltaTime);
        _push *= Mathf.Pow(PushLeft, Time.deltaTime);
        _botController.Jump(_offset + _rise.Move(Vector3.zero, Time.deltaTime));
    }

    /// <summary>With the arms of the player. When they do nothing, it does it by itself.</summary>
    private void Flap()
    {
        var (left, right) = _arms;
        var eyes = PlayerRig.Camera.transform.position;
        _sinceStroke += Time.deltaTime;
        foreach (var (arm, side) in new[] { (left, InteractorHandedness.Left), (right, InteractorHandedness.Right) })
        {
            if (arm.Read(eyes) && !IsReading)
                Stroke(side);
        }

        var isRaised = !IsReading && (left.IsRaised || right.IsRaised);
        var isPlayers = !IsReading && (_sinceStroke < Patience || !_isFlying && isRaised);
        _ownShare = Mathf.MoveTowards(_ownShare, isPlayers ? 0 : 1, ChangeSpeed * Time.deltaTime);
        var own = FlapAlone(isPlayers);

        // Somebody who only uses one arm moves both wings with it
        var (one, other) = (left.IsRaised ? left.Height : right.Height, right.IsRaised ? right.Height : left.Height);
        var seenFromBehind = Vector3.Dot(_botModel.Backpack.right, PlayerRig.Camera.transform.right);
        var behind = Mathf.InverseLerp(-TurnedAround, TurnedAround, seenFromBehind);
        _wings.IsSpread = _isFlying || isRaised || _strokesLeft > 0;
        _wings.Beat(Mathf.Lerp(Mathf.Lerp(other, one, behind), own.Height, _ownShare),
            Mathf.Lerp(Mathf.Lerp(one, other, behind), own.Height, _ownShare));

        var force = Mathf.Lerp(Mathf.Max(left.Force, right.Force), own.Force, _ownShare);
        _push = Mathf.Min(1, _push + force * PushOfForce * Time.deltaTime);
        _rise.Push(Vector3.up * (force * RiseOfForce * Time.deltaTime));
    }

    /// <summary>The player presses the air down.</summary>
    private void Stroke(InteractorHandedness side)
    {
        if (_sinceStroke < StrokesWithin)
            ButtonOf(0).Choose();
        _sinceStroke = 0;
        _sinceExample = 0;
        SoundFlap();
        _guideController.GiveTime();
        var pointer = PlayerRig.PointerOf(side);
        if (pointer != null)
            pointer.Vibrate(StrokeVibration, VibrationDuration);
    }

    /// <summary>All the time while it flies, and now and then as an example for somebody who waits.</summary>
    private (float Height, float Force) FlapAlone(bool isPlayers)
    {
        _sinceExample += Time.deltaTime;
        if (_isFlying)
            _strokesLeft = isPlayers ? 0 : 1;
        else if (isPlayers || !ButtonOf(0).IsOffered || !CanTalk)
            _sinceExample = 0;
        else if (_sinceExample > NextExample)
            (_strokesLeft, _sinceExample) = (StrokesOfExample, 0);

        var isFlapping = _strokesLeft > 0;
        _ownSwing = Mathf.Lerp(_ownSwing, isFlapping ? 1 : 0, Smoothing.Step(SwingSpeed));
        if (isFlapping)
        {
            var before = Mathf.Floor(_ownRhythm);
            _ownRhythm += OwnRhythm * Time.deltaTime;
            if (Mathf.Floor(_ownRhythm) > before)
            {
                _strokesLeft--;
                SoundFlap();
            }
        }

        var turn = _ownRhythm * Mathf.PI * 2;
        return (Mathf.Cos(turn) * OwnHeight * _ownSwing, isFlapping ? Mathf.Max(0, Mathf.Sin(turn)) * OwnForce : 0);
    }

    private void SoundFlap()
    {
        _flapSound.transform.position = _botModel.Backpack.position;
        _flapSound.pitch = Random.Range(DeepestFlap, HighestFlap);
        _flapSound.Play();
    }

    /// <summary>Around the spacecraft and back. The harder the player flaps, the faster it goes.</summary>
    private IEnumerator Fly()
    {
        _home = _botModel.Backpack.position - _botModel.Jumped;
        _isFlying = true;
        _push = Mathf.Max(_push, FirstPush);
        _botController.SwitchMotor(false);
        _botController.LookAt(_ahead);
        var length = LengthOfWay();
        var (passed, speed, hasRemarked) = (0f, 0f, _flights > 0);
        while (passed < 1)
        {
            var fastest = Mathf.Min(Mathf.Lerp(SlowFlight, FastFlight, _push), SlowestLanding + (1 - passed) * length * Braking);
            speed = Mathf.MoveTowards(speed, fastest, SpeedingUp * Time.deltaTime);
            var step = Vector3.Distance(OffsetAt(passed), OffsetAt(passed + SmallStep));
            passed = Mathf.Min(1, passed + speed * Time.deltaTime * SmallStep / step);
            _offset = OffsetAt(passed);
            _ahead.position = _home + OffsetAt(passed + LooksAhead);
            if (passed > LooksBackAt)
                _botController.LookAt(null);
            if (!hasRemarked && passed > SaysItAt && CanTalk)
            {
                Remark(FlyMoment);
                hasRemarked = true;
            }

            _guideController.GiveTime();
            yield return null;
        }

        Land();
    }

    private void Land()
    {
        _isFlying = false;
        _botController.SwitchMotor(true);
        _botController.LookAt(null);
    }

    private float LengthOfWay()
    {
        const int steps = 60;
        return Enumerable.Range(0, steps).Sum(i => Vector3.Distance(OffsetAt(i / (float)steps), OffsetAt((i + 1f) / steps)));
    }

    /// <summary>From its own place, in one smooth line through all points and back.</summary>
    /// <param name="passed">From 0 to 1</param>
    private Vector3 OffsetAt(float passed)
    {
        var at = passed * (_way.Length + 1);
        var first = Mathf.FloorToInt(at);
        var t = at - first;
        var (a, b, c, d) = (PointOf(first - 1), PointOf(first), PointOf(first + 1), PointOf(first + 2));
        return .5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * (t * t) + (3 * b - a - 3 * c + d) * (t * t * t));
    }

    /// <param name="number">0 is its own place. Every second flight goes around the other way</param>
    private Vector3 PointOf(int number)
    {
        var count = _way.Length + 1;
        number = (number + count) % count;
        if (number == 0)
            return Vector3.zero;

        return _way[_flights % 2 == 0 ? number - 1 : count - 1 - number].position - _home;
    }
}
