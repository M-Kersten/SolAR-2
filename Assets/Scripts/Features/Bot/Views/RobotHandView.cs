using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The hand that the robot holds out when it asks something. Taking it is a yes: the player reaches for it, or points at it
/// and holds still or presses. A drawn circle around it shows that the robot waits for an answer. When the robot gives
/// something, all of that is about the thing in its hand.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(PropButton))]
public class RobotHandView : MonoBehaviour
{
    // Between the hands, in metres. A hand that only passes by is not an answer
    private const float TakeDistance = .12f;
    /// <summary>From the middle of something that it gives. The player can also take that by its grip.</summary>
    private const float TakeThingDistance = .2f;
    private const float TakeDuration = .22f;
    private const float VibrationStrength = .6f;
    private const float VibrationDuration = .12f;
    // While the player holds it: two soft beats, and then a pause. The hand can move a bit further without letting go
    private const float HoldingDistance = .3f;
    private const float Heartbeat = 1.05f;
    private const float FirstBeat = .1f;
    private const float SecondBeat = .34f;
    private const float FirstBeatStrength = .24f;
    private const float SecondBeatStrength = .15f;
    private const float BeatDuration = .06f;

    // Seen by the player, so the hand itself is not in front of it
    private const float RingInFront = .03f;
    // From the middle to the line, in metres. After a yes it grows and goes away
    private const float RingRadius = .038f;
    private const float RingRadiusOfThing = .083f;
    private const float RingGrowth = .012f;
    private const float RingStrength = .8f;
    private const float DrawingDuration = .7f;
    private const float FadeDuration = .5f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private DrawnRingView _ring;

    private AudioSource _audioSource;
    private PropButton _button;
    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    /// <summary>From 0 to 1: how much of the ring is drawn.</summary>
    private float _drawn;
    /// <summary>From 1 to 0, when the robot doesn't wait any more.</summary>
    private float _strength;
    /// <summary>How long a hand of the player is close enough.</summary>
    private float _touched;
    private bool _isAnswered;
    /// <summary>How long the player already holds the hand.</summary>
    private float _held;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _button = GetComponent<PropButton>();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _button.ShowsHolding = true;

        _botModel.OnBotStateChanged += WaitForAnswer;
        _botModel.OnHeardYes += Confirm;
        _button.OnPressed += Press;
    }

    private void Start() => _button.SetEnabled(false);

    private void OnDestroy()
    {
        _botModel.OnBotStateChanged -= WaitForAnswer;
        _botModel.OnHeardYes -= Confirm;
    }

    private bool IsOffered => _botModel.IsAsking && !_isAnswered && !_menuModel.IsOpen;

    private void WaitForAnswer()
    {
        _isAnswered = false;
        _touched = 0;
        _held = 0;
    }

    private void Confirm(Transform playerHand)
    {
        _isAnswered = true;
        _audioSource.Play();
        _playerRig.Vibrate(VibrationStrength, VibrationDuration);
    }

    private void Press() => _botController.SayYes(_button.PressedBy);

    /// <summary>After the robot has moved its arms.</summary>
    private void LateUpdate()
    {
        transform.position = (_botModel.Thing != null ? _botModel.Thing : _botModel.OfferedHand).position;
        _button.SetEnabled(IsOffered);
        if (IsOffered)
            FeelForPlayer();
        if (_botModel.IsHoldingHands)
            FeelHeartbeat();

        ShowRing();
    }

    private void FeelForPlayer()
    {
        var pointer = FindHandWithin(_botModel.Thing != null ? TakeThingDistance : TakeDistance);
        _touched = pointer != null ? _touched + Time.deltaTime : 0;
        if (_touched >= TakeDuration)
            _botController.SayYes(pointer.handedness, pointer.HandOrigin());
    }

    /// <summary>The player feels it in the controller that holds the hand of the robot.</summary>
    private void FeelHeartbeat()
    {
        var before = _held;
        _held += Time.deltaTime;
        Beat(FirstBeat, FirstBeatStrength);
        Beat(SecondBeat, SecondBeatStrength);

        void Beat(float moment, float strength)
        {
            var isNow = Mathf.Floor((_held - moment) / Heartbeat) > Mathf.Floor((before - moment) / Heartbeat);
            if (isNow && FindHandWithin(HoldingDistance) is { } pointer)
                pointer.Vibrate(strength, BeatDuration);
        }
    }

    /// <summary>A controller counts as the hand that holds it. Null when no hand is that close.</summary>
    private NearFarInteractor FindHandWithin(float distance)
    {
        foreach (var side in Hands)
        {
            var pointer = _playerRig.PointerOf(side);
            if (pointer != null && Vector3.Distance(pointer.HandOrigin().position, transform.position) < distance)
                return pointer;
        }

        return null;
    }

    /// <summary>It is drawn when the robot holds out its hand, and once more while the player holds still on it.</summary>
    private void ShowRing()
    {
        _drawn = IsOffered ? Mathf.MoveTowards(_drawn, 1, Time.deltaTime / DrawingDuration) : _drawn;
        _strength = IsOffered ? 1 : Mathf.MoveTowards(_strength, 0, Time.deltaTime / FadeDuration);
        if (_strength <= 0)
        {
            _drawn = 0;
            _ring.Hide();
            return;
        }

        var eyes = _playerRig.Camera.transform.position;
        var middle = Vector3.MoveTowards(transform.position, eyes, RingInFront);
        var radius = (_botModel.Thing != null ? RingRadiusOfThing : RingRadius) + (_isAnswered ? RingGrowth * (1 - _strength) : 0);
        var angle = Mathf.Atan(radius / Vector3.Distance(middle, eyes)) * Mathf.Rad2Deg;
        _ring.Show(middle, angle, RingStrength * _strength, Mathf.SmoothStep(0, 1, _drawn), _isAnswered ? 1 : _button.Held);
    }
}
