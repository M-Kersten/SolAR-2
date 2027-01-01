using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// For one hand of the player: pointing at something and holding still is a press, because pinching is difficult for small
/// hands. A drawn circle shows how long it still takes. The sun comes along with the hand, and stays where that holds still
/// again.
/// </summary>
public class SteadyHandView : MonoBehaviour
{
    private const float HoldingTime = 1;
    /// <summary>A hand that only passes by would draw circles everywhere.</summary>
    private const float ShowDelay = .15f;
    private const float AppearDuration = .15f;
    /// <summary>From the eyes, in metres. What is closer gets pressed with a finger, and then a hand points at everything.</summary>
    private const float FingerDistance = .62f;
    /// <summary>In degrees. Something new can appear where the hand still points, and nobody has chosen that yet.</summary>
    private const float LeastTurn = 2.5f;
    /// <summary>The same for a hand that touches something, in metres.</summary>
    private const float LeastReach = .05f;
    /// <summary>In seconds. After a yes the hand is still with the robot, and pointing at it is no tap until it has let go.</summary>
    private const float LettingGoTime = 1;

    /// <summary>Before the sun stays somewhere it has to go somewhere.</summary>
    private const int LeastSteps = 3;
    /// <summary>
    /// In metres for every metre from the eyes, because further away the same step looks smaller. A hand is never quite still,
    /// and what is less than a step is trembling.
    /// </summary>
    private const float Step = .04f;
    private const float SettlingTime = 1.4f;
    private const float SettlingShowDelay = .4f;

    // Of the circle, from the middle to the line as the player sees it, in degrees
    private const float SmallestAngle = 2.2f;
    private const float LargestAngle = 5.2f;
    /// <summary>The sun gets a circle around all of it, however close it is.</summary>
    private const float LargestSunAngle = 25;
    private const float Margin = 1.15f;
    // In metres
    private const float MostInFront = .12f;
    private const float ClosestRing = .3f;

    [SerializeField]
    private InteractorHandedness _hand;

    [SerializeField]
    private DrawnRingView _ring;

    private BotModel _botModel;
    private ExplanationModel _explanationModel;
    private FaderModel _faderModel;
    private MenuModel _menuModel;
    private MinigameModel _minigameModel;
    private PlayerRig _playerRig;
    private NearFarInteractor _pointer;
    private XRBaseInteractable _target;
    private PropButton _button;
    /// <summary>From 0 to 1: how long the player already holds still on the target.</summary>
    private float _held;
    /// <summary>It counts once. After that the hand first has to point at something else.</summary>
    private bool _isDone;
    /// <summary>The hand still points where it just pressed something, or where it pointed at a place.</summary>
    private bool _isResting;
    private Vector3 _restingDirection;
    private Vector3 _restingSpot;
    /// <summary>Goes down to 0 when the hand is no longer with the robot.</summary>
    private float _lettingGo;
    /// <summary>The sun, while it comes along with the hand.</summary>
    private XRGrabInteractable _carried;
    private Vector3 _sunSpot;
    private int _steps;
    private float _still;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _explanationModel = App.Get<ExplanationModel>();
        _faderModel = App.Get<FaderModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameModel = App.Get<MinigameModel>();
        _playerRig = App.Get<PlayerRig>();
        _botModel.OnHeardYes += StartLettingGo;
    }

    private void OnDestroy() => _botModel.OnHeardYes -= StartLettingGo;

    private void StartLettingGo(Transform playerHand) => _lettingGo = LettingGoTime;

    private void Update()
    {
        // The headset loses the hand now and then, and a controller can take over
        var pointer = _playerRig.PointerOf(_hand);
        if (_carried != null && (pointer != _pointer || _faderModel.IsFading || _menuModel.IsOpen))
            LetGo();
        _pointer = pointer;

        if (_pointer == null)
            Aim(null);
        else if (_carried != null)
            Carry();
        else
            Wait();
    }

    // --- Pressing ---

    private void Wait()
    {
        var target = _pointer.interactablesHovered.Count > 0 ? (XRBaseInteractable)_pointer.interactablesHovered[0] : null;
        var isStillWithRobot = _botModel.IsHoldingHands || _lettingGo > 0 && IsRobot(target);
        _lettingGo = isStillWithRobot ? LettingGoTime : _lettingGo - Time.deltaTime;
        // A place waits for the player itself, with a circle of its own
        var isPlace = target != null && target.TryGetComponent<LandmarkView>(out _);
        if (isPlace || _pointer.hasSelection)
            Rest();
        else if (HasMoved())
            _isResting = false;

        Aim(!isPlace && CanHoldStillOn(target) ? target : null);
        _isDone |= _pointer.hasSelection;
        if (_target == null || _isDone || _isResting)
        {
            _held = 0;
            ShowHolding();
            return;
        }

        _held = Mathf.Min(1, _held + Time.deltaTime / HoldingTime);
        ShowHolding();
        if (_held < 1)
            return;

        _isDone = true;
        Rest();
        // This one waits itself, and faster with a press
        if (!_target.TryGetComponent<PatientButton>(out _))
            Press();
    }

    private bool CanHoldStillOn(XRBaseInteractable target)
    {
        if (target == null || _playerRig.HasBusyHands && !_menuModel.IsOpen && !_botModel.IsAsking)
            return false;
        // During a game the robot is not what the hand is after, unless it asks something. And when somebody explains
        // something, a tap would cut that off
        var isBusy = _minigameModel.Current != null || _explanationModel.Current != null;
        if (IsRobot(target) && (_lettingGo > 0 || isBusy && !_botModel.IsAsking))
            return false;
        if (target.TryGetComponent<PropButton>(out var button) && button.NeedsPress)
            return false;

        return target is XRGrabInteractable
            || Vector3.Distance(target.transform.position, _playerRig.Camera.transform.position) > FingerDistance;
    }

    private static bool IsRobot(XRBaseInteractable target) => target != null && target.TryGetComponent<RetrobotView>(out _);

    private static bool IsRobotOrHand(XRBaseInteractable target)
    {
        return IsRobot(target) || target != null && target.TryGetComponent<RobotHandView>(out _);
    }

    private void Aim(XRBaseInteractable target)
    {
        if (target == _target)
            return;

        // The robot floats up and down, so now and then its hand is in front of its body. Both of them are the same yes
        var isSameYes = _botModel.IsAsking && IsRobotOrHand(_target) && IsRobotOrHand(target);
        var held = isSameYes ? _held : 0;
        _held = 0;
        ShowHolding();
        _target = target;
        _button = target != null ? target.GetComponent<PropButton>() : null;
        _held = held;
        _isDone &= isSameYes;
    }

    private void Rest()
    {
        _isResting = true;
        _restingDirection = _pointer.BeamOrigin().forward;
        _restingSpot = _pointer.HandOrigin().position;
    }

    private bool HasMoved()
    {
        return _pointer.IsTouching()
            ? Vector3.Distance(_pointer.HandOrigin().position, _restingSpot) > LeastReach
            : Vector3.Angle(_pointer.BeamOrigin().forward, _restingDirection) > LeastTurn;
    }

    private void Press()
    {
        var target = (IXRSelectInteractable)_target;
        if (_target is XRGrabInteractable sun)
        {
            _carried = sun;
            _sunSpot = sun.transform.position;
            _steps = 0;
            _still = 0;
            _pointer.StartManualInteraction(target);
            return;
        }

        var manager = _pointer.interactionManager;
        manager.SelectEnter(_pointer, target);
        if (_pointer.IsSelecting(target))
            manager.SelectExit(_pointer, target);
    }

    private void ShowHolding()
    {
        var isShownByTarget = _button != null && _button.ShowsHolding;
        if (isShownByTarget)
            _button.Held = _held;

        var strength = Mathf.Clamp01((_held * HoldingTime - ShowDelay) / AppearDuration);
        if (strength > 0 && !isShownByTarget)
            DrawAround(_target, strength, _held);
        else
            _ring.Hide();
    }

    // --- Carrying the sun ---

    private void Carry()
    {
        // The sun itself, because a hand that holds it can go somewhere else without turning
        var sun = _carried.transform.position;
        if (Vector3.Distance(sun, _sunSpot) > Step * Vector3.Distance(sun, _playerRig.Camera.transform.position))
        {
            _sunSpot = sun;
            _steps++;
            _still = 0;
        }

        _still += Time.deltaTime;
        if (_steps < LeastSteps || _still < SettlingShowDelay)
        {
            _ring.Hide();
            return;
        }

        var settled = Mathf.InverseLerp(SettlingShowDelay, SettlingTime, _still);
        DrawAround(_carried, Mathf.Clamp01((_still - SettlingShowDelay) / AppearDuration), settled);
        if (settled < 1)
            return;

        LetGo();
    }

    /// <summary>Also when the headset lost the hand. The toolkit would grab the next thing that it points at.</summary>
    private void LetGo()
    {
        _carried = null;
        _ring.Hide();
        if (_pointer == null)
            return;

        if (_pointer.isPerformingManualInteraction)
            _pointer.EndManualInteraction();
        Rest();
    }

    // --- The circle ---

    /// <summary>Around the sun or something small. On something large it is where the beam ends, or where the hand is.</summary>
    private void DrawAround(XRBaseInteractable target, float strength, float held)
    {
        var box = target.colliders[0].bounds;
        var eyes = _playerRig.Camera.transform.position;
        var toMiddle = box.center - eyes;
        var size = Mathf.Max(box.extents.x, box.extents.y, box.extents.z);
        var isSun = target is XRGrabInteractable;
        var largest = isSun ? LargestSunAngle : LargestAngle;
        var angle = Mathf.Clamp(Mathf.Atan(size / toMiddle.magnitude) * Mathf.Rad2Deg * Margin, SmallestAngle, largest);

        var isTouching = _pointer.IsTouching();
        _pointer.TryGetCurveEndPoint(out var spot);
        if (isTouching)
            spot = _pointer.HandOrigin().position;
        var isAround = isSun || angle < largest && (isTouching || Vector3.Angle(spot - eyes, toMiddle) < largest);
        var toRing = (isAround ? box.center : spot) - eyes;
        var distance = Mathf.Max(ClosestRing, toRing.magnitude - Mathf.Min(box.extents.magnitude, MostInFront));
        _ring.Show(eyes + toRing.normalized * distance, angle, strength, held: held);
    }
}
