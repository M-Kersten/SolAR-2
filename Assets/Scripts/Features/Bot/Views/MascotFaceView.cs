using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// Gives the mascot its moods. It moves the two eyes on its LED screen and the antenna, so that both go with the clip it
/// plays. In between it blinks and looks around, and its scarf waves behind it.
/// The state names are those in RetroBot.controller, the screen is in Mascot.shader, the blend shapes are in Mascot.fbx.
/// </summary>
[RequireComponent(typeof(Animator))]
public class MascotFaceView : MonoBehaviour
{
    private const float ExpressionSpeed = 16;
    private const float GlanceSpeed = 22;
    private const float BlinkDuration = .18f;
    private const float ClosedEye = .45f;
    private const float TalkSpeed = 7;
    // The tails of the scarf stay behind when it flies: how far their tips, for every metre per second. All sizes of the
    // scarf are for a robot that is 1 high
    private const float ScarfPull = .15f;
    private const float MostPull = .23f;
    // How high the waves in them are when it hangs still, and in a fast flight
    private const float CalmWaves = .018f;
    private const float FastWaves = .046f;
    private const float FastFlight = 1.6f;
    private const float WaveSpeed = 4.2f;
    private const float FastWaveSpeed = 15;
    private const float DoubleBlinkChance = .25f;
    private const float DoubleBlinkPause = .1f;

    // The antenna is a spring: it swings when the head moves, and gets a flick when the mood changes
    private const float AntennaStiffness = 210;
    private const float AntennaDamping = 6.5f;
    private const float AntennaWeight = 9;
    private const float AntennaFlick = 11;
    /// <summary>How long it smiles after the player took its hand, in seconds.</summary>
    private const float GladDuration = 2.5f;
    private const float AntennaHeight = .25f;
    private const float MaxHeadSpeed = 4;

    /// <summary>The tails are flat ribbons on their side, so they wave forward and back.</summary>
    private static readonly Vector3 WaveDirection = new(-.2f, .45f, 1);
    private static readonly Vector2 BlinkPause = new(1.8f, 5);
    private static readonly Vector2 GlancePause = new(1.2f, 3.5f);
    private static readonly Vector2 GlanceReach = new(2.2f, 1.2f);
    // How far the eyes go when the head still has to turn: in LEDs for every degree, and at most
    private const float EyesPerDegree = .2f;
    private static readonly Vector2 EyesReach = new(4.6f, 2.2f);
    /// <summary>Who suddenly looks this far aside, blinks. In degrees</summary>
    private const float FarLook = 24;

    private static readonly int LeftEye = Shader.PropertyToID("_LeftEye");
    private static readonly int LeftLids = Shader.PropertyToID("_LeftLids");
    private static readonly int RightEye = Shader.PropertyToID("_RightEye");
    private static readonly int RightLids = Shader.PropertyToID("_RightLids");
    private static readonly int Voice = Shader.PropertyToID("_Voice");
    private static readonly int ScarfPulled = Shader.PropertyToID("_ScarfPull");
    private static readonly int ScarfWave = Shader.PropertyToID("_ScarfWave");

    private static readonly Expression Neutral = Expression.Of(new Eye(10.4f, 0, 5.8f, 7.8f));
    private static readonly Expression Happy = Expression.Of(new Eye(10.4f, .5f, 7, 7, bottom: -9.5f, arch: 11));
    private static readonly Expression Sad = Expression.Of(new Eye(10.2f, -1, 5.8f, 7, top: 1.8f, slope: -.5f), 1);
    private static readonly Expression Angry = Expression.Of(new Eye(10, -.5f, 6.2f, 7, top: 1.6f, slope: .55f));
    private static readonly Expression Surprised = Expression.Of(new Eye(10.8f, .6f, 7, 9.2f));
    private static readonly Expression Thinking = new(new Eye(8.6f, 3, 5.8f, 3.2f), new Eye(-12.4f, 3.4f, 5.8f, 7.2f), .25f);
    private static readonly Expression Closed = Expression.Of(new Eye(10.4f, -1, 6.6f, 1.1f), .6f);
    private static readonly Expression Wink = new(new Eye(10.4f, .4f, 6, 8), new Eye(-10.4f, -.5f, 7, 6, bottom: -8, arch: 11.5f));

    private static readonly (Expression Expression, string[] States)[] StatesByExpression =
    {
        (Happy, new[] { "Flip_Happy", "Giggle", "Spin", "Wave_Emphatic", "Hat_Gesture" }),
        (Wink, new[] { "Wave_Simple", "Nod_Yes" }),
        (Sad, new[] { "Dissapointed_Slow_Shake", "Facepalm", "Take_Damage_1" }),
        (Angry, new[] { "Angry_Dramatic" }),
        (Surprised, new[] { "Get_Attention", "Huh", "Shock_And_Awe" }),
        (Thinking, new[] { "Thinking", "Distracted_1" })
    };

    /// <summary>Where it looks while it talks, in LEDs. When it presents something, that is at its own hand.</summary>
    private static readonly Dictionary<int, Vector2> GazeByTalkState = new()
    {
        [Animator.StringToHash("Talking_Head")] = Vector2.zero,
        [Animator.StringToHash("Talking_Head_Hands")] = Vector2.zero,
        [Animator.StringToHash("Talking_Head_Hands_Body")] = Vector2.zero,
        [Animator.StringToHash("Present_Left")] = new Vector2(4.2f, -1),
        [Animator.StringToHash("Present_Right")] = new Vector2(-4.2f, -1)
    };

    [SerializeField]
    private SkinnedMeshRenderer Face;

    /// <summary>The whole robot is one mesh, and its face is a part of that.</summary>
    public SkinnedMeshRenderer Skin => Face;

    /// <summary>Smiles as long as its animation has no expression of its own.</summary>
    public bool IsHappy { get; set; }

    /// <summary>Whose voice moves its eyes. Null for the robot that flies along.</summary>
    public Mouth Mouth { get; set; }

    /// <summary>Keeps its eyes shut, whatever it does.</summary>
    public bool HasClosedEyes { get; set; }

    /// <summary>How far the head still has to turn, in degrees to its own left and up. The eyes look there already.</summary>
    public Vector2 Ahead { get; set; }

    private readonly Dictionary<int, Expression> _expressionByState = new();
    private Animator _animator;
    private DialogModel _dialogModel;
    private Material _screen;
    private Expression _current = Neutral;
    private Vector2 _glance;
    private Vector2 _glanceGoal;
    private Vector2 _ahead;
    private bool _isLookingFar;
    private Transform _head;
    private Vector3 _headUp;
    private Vector3 _lastAntennaPosition;
    private float _headSpeed;
    private float _antennaBend;
    private float _antennaSpeed;
    private int _state;
    private readonly Spring _scarf = new(9, .55f);
    private float _scarfPhase;
    private int _antennaInShape;
    private int _antennaOutShape;
    private int _antennaDroopShape;
    private float _nextBlink;
    private float _gladUntil;
    private float _nextGlance;
    private float _voice;

    private void Awake()
    {
        _animator = GetComponent<Animator>();
        _dialogModel = App.Get<DialogModel>();
        // The same copy as the one RetrobotView colours
        _screen = Face.material;
        _antennaInShape = Face.sharedMesh.GetBlendShapeIndex("AntennaIn");
        _antennaOutShape = Face.sharedMesh.GetBlendShapeIndex("AntennaOut");
        _antennaDroopShape = Face.sharedMesh.GetBlendShapeIndex("AntennaDroop");
        _head = Face.bones.Single(bone => bone.name == "Head");
        _headUp = _head.InverseTransformDirection(transform.up);

        foreach (var (expression, states) in StatesByExpression)
        foreach (var state in states)
            _expressionByState[Animator.StringToHash(state)] = expression;
    }

    private void OnEnable() => _lastAntennaPosition = AntennaPosition();

    private void OnDestroy() => Destroy(_screen);

    /// <summary>Something nice happens to it: it blinks, its antenna swings, and it smiles for a while.</summary>
    public void Cheer()
    {
        _gladUntil = Time.time + GladDuration;
        _nextBlink = Time.time;
        _antennaSpeed += AntennaFlick;
    }

    // After the Animator, so that the face changes in the same frame as the body
    private void LateUpdate()
    {
        var state = _animator.IsInTransition(0)
            ? _animator.GetNextAnimatorStateInfo(0)
            : _animator.GetCurrentAnimatorStateInfo(0);
        var isCalm = !_expressionByState.TryGetValue(state.shortNameHash, out var goal);
        var isTalking = GazeByTalkState.TryGetValue(state.shortNameHash, out var gaze);
        if (state.shortNameHash != _state && !isCalm)
            _antennaSpeed += AntennaFlick;
        _state = state.shortNameHash;
        if (HasClosedEyes)
            (isCalm, goal) = (false, Closed);
        else if (isCalm && (IsHappy || Time.time < _gladUntil))
            (isCalm, goal) = (false, Happy);

        _current = Expression.Lerp(_current, isCalm ? Neutral : goal, Smoothing.Step(ExpressionSpeed));
        // A line that has not been recorded or measured has no voice to go along with
        var hasVoice = _dialogModel.IsVoiceHeard && _dialogModel.HasLoudness;
        var loudness = _dialogModel.Speaker != Mouth ? 0 : hasVoice ? _dialogModel.Loudness() : isTalking ? Mumble() : 0;
        _voice = Mathf.Lerp(_voice, loudness, Smoothing.Step(ExpressionSpeed));
        LookAround(isCalm, gaze);

        LookAhead();
        Show(_screen, _current, _glance + _ahead, isCalm ? OpenEyes() : 1, _voice);
        // In steps that a spring can follow, also when a frame takes long
        var deltaTime = Mathf.Clamp(Time.deltaTime, .001f, .04f);
        var position = AntennaPosition();
        var speed = (position - _lastAntennaPosition) / deltaTime;
        _lastAntennaPosition = position;
        MoveAntenna(speed / Scale, deltaTime);
        MoveScarf(speed, deltaTime);
    }

    // The mascot appears by growing from nothing
    private float Scale => Mathf.Max(transform.lossyScale.y, .01f);

    private Vector3 AntennaPosition() => _head.position + _head.TransformDirection(_headUp) * (AntennaHeight * Scale);

    /// <param name="speed">Of the head, as if the robot has its full size</param>
    private void MoveAntenna(Vector3 speed, float deltaTime)
    {
        var headSpeed = Mathf.Clamp(Vector3.Dot(speed, transform.right), -MaxHeadSpeed, MaxHeadSpeed);

        // The top stays behind when the head starts to move
        _antennaSpeed -= (headSpeed - _headSpeed) * AntennaWeight;
        _antennaSpeed -= (_antennaBend * AntennaStiffness + _antennaSpeed * AntennaDamping) * deltaTime;
        var bend = _antennaBend + _antennaSpeed * deltaTime;
        _antennaBend = Mathf.Clamp(bend, -1, 1);
        if (bend != _antennaBend)
            _antennaSpeed = 0;
        _headSpeed = headSpeed;

        Face.SetBlendShapeWeight(_antennaOutShape, Mathf.Max(_antennaBend, 0) * 100);
        Face.SetBlendShapeWeight(_antennaInShape, Mathf.Max(-_antennaBend, 0) * 100);
        Face.SetBlendShapeWeight(_antennaDroopShape, _current.Droop * 100);
    }

    /// <summary>The waves themselves run in the shader.</summary>
    private void MoveScarf(Vector3 speed, float deltaTime)
    {
        // Something that is suddenly somewhere else did not fly there
        var pull = _scarf.Move(Vector3.ClampMagnitude(speed * -ScarfPull, MostPull), deltaTime) * Scale;
        var fast = Mathf.Clamp01(speed.magnitude / FastFlight);
        _scarfPhase = Mathf.Repeat(_scarfPhase + Mathf.Lerp(WaveSpeed, FastWaveSpeed, fast) * deltaTime, 2 * Mathf.PI);
        Vector4 wave = transform.TransformDirection(WaveDirection) * (Mathf.Lerp(CalmWaves, FastWaves, fast) * Scale);
        wave.w = _scarfPhase;
        _screen.SetVector(ScarfPulled, pull);
        _screen.SetVector(ScarfWave, wave);
    }

    private static void Show(Material screen, Expression expression, Vector2 glance, float open, float voice)
    {
        // There is no mouth: while it talks, the eyes move with the voice
        var height = open * (1 - voice * .16f);
        screen.SetVector(LeftEye, expression.Left.Place(glance, height));
        screen.SetVector(LeftLids, expression.Left.Lids);
        screen.SetVector(RightEye, expression.Right.Place(glance, height));
        screen.SetVector(RightLids, expression.Right.Lids);
        screen.SetFloat(Voice, voice);
    }

    private void LookAround(bool isCalm, Vector2 gaze)
    {
        if (!isCalm)
            _glanceGoal = Vector2.zero;
        else if (Time.time > _nextGlance)
        {
            // Every other look is at the player
            var away = gaze == Vector2.zero ? Vector2.Scale(Random.insideUnitCircle, GlanceReach) : gaze;
            _glanceGoal = _glanceGoal == Vector2.zero ? away : Vector2.zero;
            _nextGlance = Time.time + Random.Range(GlancePause.x, GlancePause.y);
        }

        _glance = Vector2.Lerp(_glance, _glanceGoal, Smoothing.Step(GlanceSpeed));
    }

    /// <summary>The eyes are there first, and wait for the head.</summary>
    private void LookAhead()
    {
        var far = Ahead * EyesPerDegree;
        var goal = new Vector2(Mathf.Clamp(far.x, -EyesReach.x, EyesReach.x), Mathf.Clamp(far.y, -EyesReach.y, EyesReach.y));
        _ahead = Vector2.Lerp(_ahead, goal, Smoothing.Step(GlanceSpeed));

        var isLookingFar = Ahead.magnitude > FarLook;
        if (isLookingFar && !_isLookingFar)
            _nextBlink = Time.time;
        _isLookingFar = isLookingFar;
    }

    private float OpenEyes()
    {
        var elapsed = Time.time - _nextBlink;
        if (elapsed > BlinkDuration)
            _nextBlink = Time.time + (Random.value < DoubleBlinkChance ? DoubleBlinkPause : Random.Range(BlinkPause.x, BlinkPause.y));

        return elapsed is > 0 and < BlinkDuration ? 1 - Mathf.Sin(elapsed / BlinkDuration * Mathf.PI) : 1;
    }

    private static float Mumble() => Mathf.Clamp01(Mathf.PerlinNoise1D(Time.time * TalkSpeed) * 1.8f - .4f);

    /// <summary>
    /// An eye in LEDs, seen from the middle of the screen. X goes to the mascot's own left. Top and bottom are where the
    /// lids cut it, from its own middle. Slope tilts the top lid, arch bends the bottom one up.
    /// </summary>
    private readonly struct Eye
    {
        private readonly Vector4 _shape;
        public readonly Vector4 Lids;

        private Eye(Vector4 shape, Vector4 lids)
        {
            _shape = shape;
            Lids = lids;
        }

        public Eye(float x, float y, float width, float height, float top = 20, float slope = 0, float bottom = -20, float arch = 0)
            : this(new Vector4(x, y, width, height), new Vector4(top, slope, bottom, arch)) { }

        public Eye Mirrored() => new(Vector4.Scale(_shape, new Vector4(-1, 1, 1, 1)), Vector4.Scale(Lids, new Vector4(1, -1, 1, 1)));

        public Vector4 Place(Vector2 glance, float open) =>
            new(_shape.x + glance.x, _shape.y + glance.y, _shape.z, Mathf.Max(_shape.w * open, ClosedEye));

        public static Eye Lerp(Eye from, Eye to, float t) => new(Vector4.Lerp(from._shape, to._shape, t), Vector4.Lerp(from.Lids, to.Lids, t));
    }

    private readonly struct Expression
    {
        public readonly Eye Left;
        public readonly Eye Right;
        /// <summary>How far the antenna hangs down, from 0 to 1.</summary>
        public readonly float Droop;

        public Expression(Eye left, Eye right, float droop = 0)
        {
            Left = left;
            Right = right;
            Droop = droop;
        }

        public static Expression Of(Eye left, float droop = 0) => new(left, left.Mirrored(), droop);

        public static Expression Lerp(Expression from, Expression to, float t) =>
            new(Eye.Lerp(from.Left, to.Left, t), Eye.Lerp(from.Right, to.Right, t), Mathf.Lerp(from.Droop, to.Droop, t));
    }
}
