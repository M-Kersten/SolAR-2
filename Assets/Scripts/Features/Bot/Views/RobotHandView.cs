using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The hand that the robot holds out when it asks something. Taking it is a yes: the player reaches for it, or points at it
/// and presses. A ring of light around it shows that the robot waits for an answer.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(PropButton))]
public class RobotHandView : MonoBehaviour
{
    // Between the hands, in metres. A hand that only passes by is not an answer
    private const float TakeDistance = .12f;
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
    private const float RingSize = .092f;
    // The ring breathes, slowly
    private const float BeatSize = .0045f;
    private const float BeatStrength = .19f;
    private const float BeatSpeed = 3.4f;
    // After a yes it grows and goes away
    private const float FlashGrowth = .1f;
    private const float FlashDuration = .5f;
    private const float AppearDuration = .45f;

    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField, Tooltip("One metre wide")]
    private Renderer _ring;

    private AudioSource _audioSource;
    private PropButton _button;
    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private MaterialPropertyBlock _light;
    /// <summary>From 0 to 1: how much the ring is there.</summary>
    private float _presence;
    /// <summary>From 1 to 0, after a yes.</summary>
    private float _flash;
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
        _light = new MaterialPropertyBlock();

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
        _flash = 1;
        _audioSource.Play();
        _playerRig.Vibrate(VibrationStrength, VibrationDuration);
    }

    private void Press() => _botController.SayYes();

    /// <summary>After the robot has moved its arms.</summary>
    private void LateUpdate()
    {
        transform.position = _botModel.OfferedHand.position;
        _button.SetEnabled(IsOffered);
        if (IsOffered)
            FeelForPlayer();
        if (_botModel.IsHoldingHands)
            FeelHeartbeat();

        _presence = Mathf.MoveTowards(_presence, IsOffered ? 1 : 0, Time.deltaTime / AppearDuration);
        _flash = Mathf.MoveTowards(_flash, 0, Time.deltaTime / FlashDuration);
        ShowRing();
    }

    private void FeelForPlayer()
    {
        var pointer = FindHandWithin(TakeDistance);
        _touched = pointer != null ? _touched + Time.deltaTime : 0;
        if (_touched >= TakeDuration)
            _botController.SayYes(pointer.HandOrigin());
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

    private void ShowRing()
    {
        _ring.enabled = _presence > 0 || _flash > 0;
        if (!_ring.enabled)
            return;

        var eyes = _playerRig.Camera.transform.position;
        var ring = _ring.transform;
        ring.position = Vector3.MoveTowards(transform.position, eyes, RingInFront);
        ring.rotation = Quaternion.LookRotation(ring.position - eyes);

        var beat = Mathf.Sin(Time.time * BeatSpeed);
        var growth = _flash > 0 ? FlashGrowth * (1 - _flash) : 0;
        ring.localScale = Vector3.one * (Mathf.SmoothStep(.6f, 1, Mathf.Max(_presence, _flash)) * (RingSize + BeatSize * beat) + growth);
        _light.SetFloat(Strength, Mathf.Max(_presence * (1 - BeatStrength * (1 - beat)), _flash));
        _ring.SetPropertyBlock(_light);
    }
}
