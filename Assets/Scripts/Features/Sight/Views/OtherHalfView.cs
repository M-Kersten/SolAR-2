using System;
using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The half of the moon Miranda that was dark when its only visitor came past. So there is no good map of it, and the paper is empty here. The player
/// draws what they think there is, with a pencil and from where they stand. Then the paper goes away, and their mountains are really there.
/// </summary>
public class OtherHalfView : SightView
{
    /// <summary>
    /// The second thing that the player can point at, after the map. The pencil lies there. Later it is for a new sheet: somebody
    /// who points at their own mountains shouldn't lose them.
    /// </summary>
    private const int TheEasel = 1;

    // The last parts of the names of the lines, in the settings of the game
    private const string DrawMoment = "Draw";
    private const string SunMoment = "Sun";

    // In seconds
    /// <summary>After the last line of a drawing.</summary>
    private const float RestTime = 2.2f;
    /// <summary>For somebody who draws nothing, or only something small.</summary>
    private const float LongestWait = 7;
    /// <summary>A player who points at the paper and doesn't press doesn't know that yet. Then it draws without that.</summary>
    private const float LongestHover = 2;
    /// <summary>A pencil that draws without a press never stops by itself.</summary>
    private const float LongestDrawing = 40;
    private const float ExampleDuration = 5;
    private const float OpenDuration = 6;
    private const float CloseDuration = 2.6f;
    private const float FillDuration = 5;
    /// <summary>So much of the opening is enough to see what it is, from 0 to 1.</summary>
    private const float EnoughOpen = .62f;

    // In metres
    private const float EnoughWidth = 4.5f;
    private const float EnoughLine = 6;
    /// <summary>With a press. Fingers that touch each other by accident draw less than that.</summary>
    private const float RealLine = 1.2f;
    private static readonly Vector3 PlaceInHand = new(0, -.005f, .05f);

    /// <summary>Of a trigger or a pinch, from 0 to 1.</summary>
    private const float Pressed = .55f;
    /// <summary>A hand always trembles a bit, and nine metres away that is a lot.</summary>
    private const float Steadiness = 9;
    /// <summary>For every degree that the pencil lags behind. Otherwise a fast hand gets round corners.</summary>
    private const float CatchUp = 24;

    /// <summary>
    /// In metres over the paper, from where a hand points to its own average place. A hand that draws runs ahead of that, also when it
    /// does so calmly. One that only hangs there trembles around it.
    /// </summary>
    private const float FarFromAverage = .5f;
    /// <summary>More than half a degree. Otherwise a tired hand never rests, and the drawing never ends.</summary>
    private const float Trembling = .1f;
    private const float AverageFollows = 1.2f;
    /// <summary>Who turns their body takes both hands along. So the hand that draws has to be so many times further from its average.</summary>
    private const float MuchFurther = 2.5f;

    // In metres per second over the paper
    private const float StillSpeed = .10f;
    /// <summary>A pencil that draws without a press first has to be put down. Otherwise it also draws its way to the paper.</summary>
    private const float PutDownSpeed = .9f;
    /// <summary>So fast goes an arm that drops. Without a press the pencil would draw a line all the way to the ground.</summary>
    private const float DropSpeed = 5;
    private const float FastLine = 4;
    private const float ScratchBuzz = .14f;
    private const float ScratchSpeed = 14;
    private static readonly Vector2 ScratchPitch = new(1.25f, 1.75f);

    private const float OpenVibration = .35f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    /// <summary>What the robot draws when the player doesn't: two mountains. From 0 to 1 over the paper, and in metres above the horizon.</summary>
    private static readonly Vector2[] Example =
    {
        new(.30f, .5f), new(.335f, 1.5f), new(.37f, 3.1f), new(.385f, 3.35f), new(.40f, 3.0f), new(.43f, 1.7f), new(.445f, 1.55f), new(.47f, 2.2f),
        new(.50f, 4.0f), new(.515f, 4.3f), new(.53f, 3.9f), new(.57f, 2.2f), new(.61f, 1.0f), new(.64f, .6f)
    };

    private static readonly int Filled = Shader.PropertyToID("_Filled");

    [SerializeField]
    private StandingMapView _map;

    [SerializeField]
    private DrawnMountainsView _mountains;

    [SerializeField, Tooltip("Lies on the easel. Its tip is its origin, and that points to +Z")]
    private Transform _pencil;

    [SerializeField, Tooltip("The small map on the easel. Its empty half fills up when the player has drawn that")]
    private Renderer _smallMap;

    [SerializeField, Tooltip("A loop, while the pencil goes over the paper")]
    private AudioSource _scratchSound;

    [SerializeField, Tooltip("The paper goes away, and what comes instead")]
    private AudioSource[] _openSounds;

    [SerializeField]
    private AudioSource _closeSound;

    private BotController _botController;
    private GuideController _guideController;
    private MaterialPropertyBlock _look;
    private HandyThing _pencilThing;
    private Transform _lineEnd;
    private readonly Vector3?[] _averagePlaces = new Vector3?[Hands.Length];
    private readonly float[] _fromAverage = new float[Hands.Length];
    private readonly bool[] _arePressed = new bool[Hands.Length];
    private InteractorHandedness _hand;
    private Vector3 _beam;
    private Vector3 _spot;
    private bool _isDown;
    private Vector2 _lastPlace = new(.42f, .6f);
    private bool _isTaken;
    private bool _isInHand;
    private bool _drawsByItself;
    private bool _isFinished;
    private float _loudest;
    private float _speed;
    private float _hovered;
    private float _rested;
    private float _drawn;
    /// <summary>During this press, in metres.</summary>
    private float _pressedLine;

    public override bool IsFinished => _isFinished;
    protected override bool KeepsHandsBusy => true;
    protected override bool NeedsBeams => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _guideController = App.Get<GuideController>();
        _look = new MaterialPropertyBlock();
        _pencilThing = new HandyThing(_pencil);
        _lineEnd = new GameObject("LineEnd").transform;
        _lineEnd.SetParent(transform, false);
        _loudest = _scratchSound.volume;
        _scratchSound.volume = 0;
        Fill(0);
    }

    protected override bool CanChoose(int choice) => choice == TheEasel || !_map.IsOpen;

    public override IEnumerator Show()
    {
        if (_map.IsOpen)
            yield return TakeNewSheet();
        yield return Draw();
        if (_map.IsEmpty)
            yield return DrawExample();

        _guideController.GiveTime();
        var eyes = PlayerRig.Camera.transform.position;
        StartCoroutine(_map.Complete());
        yield return null;
        // The lines that are still running and the mountains come from the same skyline, so both can be made at the same time
        yield return _mountains.Make(_map, eyes);
        yield return Open();
    }

    /// <summary>The player leaves. Their mountains stay, and a drawing that isn't done goes away.</summary>
    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        LetGo();
        UpdateHand();
        _pencilThing.Rest();
        if (_mountains.IsMade)
        {
            _map.Skip();
            Fill(1);
            return;
        }

        _map.Stand();
        Fill(0);
    }

    private IEnumerator TakeNewSheet()
    {
        _closeSound.Play();
        yield return _map.Close(_lastPlace, CloseDuration);
        _mountains.Clear();
        Fill(0);
    }

    private IEnumerator Draw()
    {
        _hand = ButtonOf(Chosen).UsedBy;
        _isTaken = true;
        (_rested, _drawn, _hovered, _pressedLine) = (0, 0, 0, 0);
        // Who only held still doesn't know the button of their controller. The pencil begins at once for them
        _drawsByItself = !IsPressed(_hand);
        StartCoroutine(Say(DrawMoment));
        while (_rested < (IsEnough() ? RestTime : LongestWait) && (!_drawsByItself || _drawn < LongestDrawing))
        {
            if (!IsReading)
                _rested += Time.deltaTime;
            yield return null;
        }

        LetGo();
    }

    private bool IsEnough() => _map.Width > EnoughWidth || _map.Length > EnoughLine;

    private void LetGo()
    {
        _isTaken = false;
        _speed = 0;
        if (_map != null)
            _map.Lift();
    }

    /// <summary>The robot points, and there is the line.</summary>
    private IEnumerator DrawExample()
    {
        _lineEnd.position = _map.PlaceOn(ExampleAt(0));
        _botController.PointAt(_lineEnd, ExampleDuration);
        for (var time = 0f; time < ExampleDuration; time += Time.deltaTime)
        {
            var before = _lineEnd.position;
            _lastPlace = ExampleAt(time / ExampleDuration);
            _map.Draw(_lastPlace);
            _lineEnd.position = _map.PlaceOn(_lastPlace);
            _speed = Vector3.Distance(before, _lineEnd.position) / Mathf.Max(Time.deltaTime, .001f);
            _guideController.GiveTime();
            yield return null;
        }

        LetGo();
    }

    private Vector2 ExampleAt(float passed)
    {
        var place = Mathf.SmoothStep(0, 1, passed) * (Example.Length - 1);
        var step = Mathf.Min((int)place, Example.Length - 2);
        var point = Vector2.Lerp(Example[step], Example[step + 1], place - step);
        return new Vector2(point.x, _map.PlaceOfHeight(point.y));
    }

    private IEnumerator Open()
    {
        foreach (var sound in _openSounds)
            sound.Play();
        PlayerRig.Vibrate(OpenVibration, OpenDuration * EnoughOpen);
        _lineEnd.position = _map.PlaceOn(_lastPlace);
        _botController.Marvel(_lineEnd);
        StartCoroutine(_map.Open(_lastPlace, OpenDuration));
        StartCoroutine(Say(SunMoment));
        for (var time = 0f; time < OpenDuration * EnoughOpen; time += Time.deltaTime)
        {
            Fill(Mathf.Clamp01(time / FillDuration));
            _guideController.GiveTime();
            yield return null;
        }

        _isFinished = true;
        for (var time = OpenDuration * EnoughOpen; time < OpenDuration; time += Time.deltaTime)
        {
            Fill(Mathf.Clamp01(time / FillDuration));
            yield return null;
        }

        Fill(1);
    }

    private void Fill(float passed)
    {
        _look.SetFloat(Filled, passed);
        _smallMap.SetPropertyBlock(_look);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        UpdateHand();
        if (_isInHand)
        {
            FindDrawingHand();
            Hold();
        }
        else if (!_pencilThing.IsThere)
            _pencilThing.GoHome();
        Scratch();
    }

    /// <summary>The player points at the pages of the passport with the same hand. So the pencil goes back until it is closed.</summary>
    private void UpdateHand()
    {
        var isInHand = _isTaken && !IsReading;
        if (isInHand == _isInHand)
            return;

        _isInHand = isInHand;
        Array.Clear(_averagePlaces, 0, _averagePlaces.Length);
        // Who presses already doesn't begin with that now
        Array.Fill(_arePressed, true);
        MovePencil();
    }

    /// <summary>To a hand, or back to the easel.</summary>
    private void MovePencil()
    {
        _speed = 0;
        _isDown = false;
        _beam = Vector3.zero;
        _map.Lift();
        _pencilThing.Leave();
    }

    /// <summary>
    /// The paper is so large that a hand which only hangs there can point at it first, and get the pencil. So the other hand takes it
    /// over when it begins to press, or by going over the paper while this one hardly moves. Many hands always pinch a bit, so a press
    /// that goes on and on says nothing.
    /// </summary>
    private void FindDrawingHand()
    {
        for (var i = 0; i < Hands.Length; i++)
            FollowOverPaper(i);

        var ahead = HowFarAhead();
        var next = _hand;
        for (var i = 0; i < Hands.Length; i++)
        {
            var wasPressed = _arePressed[i];
            _arePressed[i] = IsPressed(Hands[i]);
            var begins = _arePressed[i] && !wasPressed && _averagePlaces[i].HasValue && ahead < FarFromAverage;
            var isDrawing = _drawsByItself && _fromAverage[i] > Mathf.Max(FarFromAverage, ahead * MuchFurther);
            if (Hands[i] != _hand && (begins || isDrawing))
                next = Hands[i];
        }

        if (next == _hand)
            return;

        _hand = next;
        _rested = 0;
        MovePencil();
        // This hand thinks that it draws already
        _isDown = true;
    }

    /// <summary>How far the hand with the pencil runs ahead of its own average place, in metres over the paper.</summary>
    private float HowFarAhead()
    {
        var hand = Array.IndexOf(Hands, _hand);
        return hand < 0 ? 0 : _fromAverage[hand];
    }

    private void FollowOverPaper(int hand)
    {
        var pointer = PlayerRig.PointerOf(Hands[hand]);
        var origin = pointer != null ? pointer.BeamOrigin() : null;
        if (origin == null || !_map.Find(origin.position, origin.forward, out var place))
        {
            _averagePlaces[hand] = null;
            _fromAverage[hand] = 0;
            return;
        }

        var spot = _map.PlaceOn(place);
        var average = Vector3.Lerp(_averagePlaces[hand] ?? spot, spot, Smoothing.Step(AverageFollows));
        _averagePlaces[hand] = average;
        _fromAverage[hand] = Vector3.Distance(average, spot);
    }

    private void Hold()
    {
        var pointer = PlayerRig.PointerOf(_hand);
        _pencilThing.Follow(_pencilThing.InHand(pointer, PlaceInHand));
        _speed = 0;
        if (pointer == null || !_pencilThing.IsThere)
        {
            _beam = Vector3.zero;
            _map.Lift();
            return;
        }

        var origin = pointer.BeamOrigin();
        var isFirst = _beam == Vector3.zero;
        var step = Smoothing.Step(Steadiness + CatchUp * Vector3.Angle(_beam, origin.forward));
        _beam = isFirst ? origin.forward : Vector3.Slerp(_beam, origin.forward, step);
        if (!_map.Find(origin.position, _beam, out var place))
        {
            _isDown = false;
            _map.Lift();
            return;
        }

        var spot = _map.PlaceOn(place);
        if (!isFirst)
            PutDown((spot - _spot) / Mathf.Max(Time.deltaTime, .001f));
        _spot = spot;
        if (!WantsToDraw())
        {
            _map.Lift();
            return;
        }

        var line = _map.Draw(place);
        _speed = line / Mathf.Max(Time.deltaTime, .001f);
        _lastPlace = place;
        _drawn += Time.deltaTime;
        if (_speed < StillSpeed || HowFarAhead() < Trembling)
            return;

        _pressedLine += line;
        _rested = 0;
        // Somebody who draws is not waiting for the robot
        _guideController.GiveTime();
        pointer.Vibrate(ScratchBuzz * Mathf.Clamp01(_speed / FastLine), Time.deltaTime);
    }

    /// <summary>For a pencil that draws without a press: when the hand has arrived, and until the arm drops.</summary>
    private void PutDown(Vector3 speed) => _isDown = (_isDown || speed.magnitude < PutDownSpeed) && speed.y > -DropSpeed;

    private bool IsPressed(InteractorHandedness hand)
    {
        var pointer = PlayerRig.PointerOf(hand);
        return pointer != null && pointer.selectInput.ReadValue() > Pressed;
    }

    /// <summary>Who draws a line with a press knows how it works. From then on there is only a line while they do.</summary>
    private bool WantsToDraw()
    {
        if (IsPressed(_hand))
        {
            if (_pressedLine > RealLine)
                (_hovered, _drawsByItself) = (float.NegativeInfinity, false);
            return true;
        }

        _pressedLine = 0;
        _hovered += Time.deltaTime;
        _drawsByItself |= _hovered > LongestHover;
        return _drawsByItself && _isDown;
    }

    private void Scratch()
    {
        var fast = Mathf.Clamp01(_speed / FastLine);
        _scratchSound.volume = Mathf.Lerp(_scratchSound.volume, _loudest * Mathf.Sqrt(fast), Smoothing.Step(ScratchSpeed));
        _scratchSound.pitch = Mathf.Lerp(_scratchSound.pitch, Mathf.Lerp(ScratchPitch.x, ScratchPitch.y, fast), Smoothing.Step(ScratchSpeed));
        var isHeard = _scratchSound.volume > .001f;
        if (isHeard && !_scratchSound.isPlaying)
            _scratchSound.Play();
        else if (!isHeard && _scratchSound.isPlaying)
            _scratchSound.Pause();
    }
}
