using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The deck hangs beside the highest cliff that we know of, on a moon that hardly pulls. The player puts their hands up, and the deck lets
/// go. They fall for half a minute, and everything that isn't fixed floats. The deck itself never moves: the cliff goes up.
/// </summary>
public class LongFallView : SightView
{
    // The last part of the names of the lines
    private const string FallMoment = "Fall";
    private const string TeaMoment = "Tea";

    /// <summary>What the moon Miranda pulls with, in metres per second squared. On Earth it is 9.8.</summary>
    private const float Gravity = .079f;

    // In seconds. All of it would take twelve minutes
    private const float FallDuration = 28;
    private const float BrakeDuration = 6;
    private const float StopTime = FallDuration + BrakeDuration;
    private const float RiseDuration = 22;

    // In seconds after the deck let go
    private const float ScreamTime = .3f;
    /// <summary>Just before he says "Oh".</summary>
    private const float EyesOpenTime = 1.9f;
    private const float TeaTime = 9;
    private const float PointDuration = 3;

    // Hands that are up. In metres, from the eyes: two of them, or one of somebody who can't lift the other
    private const float TwoHands = -.12f;
    private const float OneHand = .12f;
    private const float HoldDuration = .35f;
    /// <summary>The robot shows how it is done, for somebody who waits. In seconds.</summary>
    private const float NextExample = 9;

    // The robot floats too: in metres and per second
    private const float FloatHeight = .11f;
    private const float FloatSpeed = .7f;
    private const float SwaySize = .025f;
    private const float SwaySpeed = .8f;

    private const float ReleaseVibration = .5f;
    private const float ReleaseVibrationDuration = .15f;
    /// <summary>In metres per second. From here on it can make somebody dizzy.</summary>
    private const float FastMovement = .5f;
    /// <summary>From the eyes to the cliff, in metres.</summary>
    private const float CliffDistance = 4.7f;

    private static readonly int Since = Shader.PropertyToID("_Since");
    private static readonly int Behind = Shader.PropertyToID("_Behind");

    [SerializeField, Tooltip("The cliff itself. It goes up while the deck falls")]
    private Transform _cliff;

    [SerializeField, Tooltip("Ice that comes loose and falls along")]
    private Renderer _crumbs;

    [SerializeField]
    private FloatingTeaView _tea;

    [SerializeField, Tooltip("The deck lets go")]
    private AudioSource _looseSound;

    [SerializeField]
    private AudioSource _iceSound;

    [SerializeField, Tooltip("A loop, while the deck has no weight")]
    private AudioSource _creakSound;

    [SerializeField, Tooltip("The deck brakes")]
    private AudioSource _brakeSound;

    private (HandGrip Grip, InteractorHandedness Side)[] _hands;
    private BotController _botController;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private MaterialPropertyBlock _look;
    private Vector3 _top;
    /// <summary>In seconds since the deck let go. Below 0 it hangs still.</summary>
    private float _time = -1;
    private float _held;
    private float _sinceExample;
    private float _float;
    private bool _hasFallen;

    public override bool IsFinished => _hasFallen;
    /// <summary>In metres below the edge.</summary>
    public float Depth => _cliff.localPosition.y - _top.y;
    /// <summary>In metres per second, and below 0 while the deck goes up again.</summary>
    public float Speed { get; private set; }
    protected override bool KeepsHandsBusy => true;

    private bool IsFalling => _time >= 0 && _time < FallDuration;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _look = new MaterialPropertyBlock();
        _hands = new[] { (new HandGrip(), InteractorHandedness.Left), (new HandGrip(), InteractorHandedness.Right) };
        _top = _cliff.localPosition;
        _landmarkModel.OnSetSail += CalmRobot;
    }

    // Not in Awake: the tea has to be ready first
    private void Start() => ShowDepth();

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnSetSail -= CalmRobot;
        PlayerRig.IsWorldMoving = false;
        CalmRobot(null);
    }

    protected override bool CanChoose(int choice) => _time < 0;

    public override IEnumerator Show()
    {
        LetGo();
        yield return new WaitForSeconds(ScreamTime);
        if (!_hasFallen)
            yield return Say(FallMoment);

        yield return new WaitUntil(() => _time > TeaTime);
        _botController.PointAt(_tea.Mug, PointDuration);
        if (!_hasFallen)
            yield return Say(TeaMoment);

        yield return new WaitUntil(() => _time > StopTime);
        _hasFallen = true;
    }

    public override void Restore()
    {
        base.Restore();
        _time = -1;
        _hasFallen = false;
        _creakSound.Stop();
        _tea.Restore();
        CalmRobot(null);
        ShowDepth();
    }

    protected override void Update()
    {
        base.Update();
        if (_time < 0)
            WaitForHands();
        else
            Move();
        FloatRobot();
    }

    /// <summary>Like in a roller coaster. It is as clear as pointing into the depth.</summary>
    private void WaitForHands()
    {
        if (!ButtonOf(0).IsOffered || IsReading)
        {
            (_held, _sinceExample) = (0, 0);
            return;
        }

        _held = AreHandsUp() ? _held + Time.deltaTime : 0;
        if (_held > HoldDuration)
        {
            _held = 0;
            ButtonOf(0).Choose();
            return;
        }

        _sinceExample = CanTalk ? _sinceExample + Time.deltaTime : 0;
        if (_sinceExample < NextExample)
            return;

        _sinceExample = 0;
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
    }

    private bool AreHandsUp()
    {
        var eyes = PlayerRig.Camera.transform.position.y;
        var (lowest, highest) = (float.MaxValue, float.MinValue);
        foreach (var (grip, side) in _hands)
        {
            var height = grip.Read(side) ? grip.Palm.position.y - eyes : float.MinValue;
            (lowest, highest) = (Mathf.Min(lowest, height), Mathf.Max(highest, height));
        }

        return lowest > TwoHands || highest > OneHand;
    }

    private void LetGo()
    {
        _time = 0;
        _looseSound.Play();
        _iceSound.PlayDelayed(.1f);
        _creakSound.Play();
        PlayerRig.Vibrate(ReleaseVibration, ReleaseVibrationDuration);
        _tea.Float();
        // Without weight it needs no motor to stay up
        _botController.SwitchMotor(false);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        _botController.CloseEyes(true);
    }

    private void Move()
    {
        var before = _time;
        _time += Time.deltaTime;
        if (before < EyesOpenTime && _time >= EyesOpenTime)
            _botController.CloseEyes(false);
        if (before < FallDuration && _time >= FallDuration)
            Brake();
        if (_time > StopTime + RiseDuration)
            _time = -1;

        _guideController.GiveTime();
        var depth = Depth;
        ShowDepth();
        Speed = (Depth - depth) / Mathf.Max(Time.deltaTime, .001f);
        PlayerRig.IsWorldMoving = Mathf.Abs(Speed) > FastMovement;
    }

    private void Brake()
    {
        _creakSound.Stop();
        _brakeSound.Play();
        _tea.Settle();
        _botController.SwitchMotor(true);
        PlayerRig.Vibrate(ReleaseVibration / 2, ReleaseVibrationDuration * 2);
    }

    private void ShowDepth()
    {
        var depth = _time < 0 ? 0 : DepthAt(_time);
        _cliff.localPosition = _top + Vector3.up * depth;
        _look.SetFloat(Since, _time);
        // Nothing brakes the ice
        _look.SetFloat(Behind, _time < FallDuration ? 0 : Gravity / 2 * _time * _time - depth);
        _crumbs.SetPropertyBlock(_look);
        _crumbs.enabled = _time < StopTime;
        _tea.ShowCliff(Mathf.Sin(Mathf.Atan2(depth, CliffDistance)));
    }

    /// <summary>In metres: a free fall, then it slows down evenly, and then it goes back to the edge.</summary>
    private static float DepthAt(float time)
    {
        if (time < FallDuration)
            return Gravity / 2 * time * time;

        const float fastest = Gravity * FallDuration;
        const float deepest = fastest * FallDuration / 2 + fastest * BrakeDuration / 2;
        if (time < StopTime)
            return deepest - fastest * (StopTime - time) * (StopTime - time) / (2 * BrakeDuration);

        return deepest * (1 - Mathf.SmoothStep(0, 1, (time - StopTime) / RiseDuration));
    }

    private void FloatRobot()
    {
        if (!IsFalling && _float < .001f)
            return;

        _float = Mathf.Lerp(_float, IsFalling ? 1 : 0, Smoothing.Step(FloatSpeed));
        var sway = new Vector3(Mathf.Sin(_time * SwaySpeed), Mathf.Sin(_time * SwaySpeed * .7f + 1), 0) * SwaySize;
        _botController.Jump((Vector3.up * FloatHeight + sway) * _float);
    }

    private void CalmRobot(LandmarkView destination)
    {
        _float = 0;
        _botController.SwitchMotor(true);
        _botController.CloseEyes(false);
        _botController.Jump(Vector3.zero);
    }
}
