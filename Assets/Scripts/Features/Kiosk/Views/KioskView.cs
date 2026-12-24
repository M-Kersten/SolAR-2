using DG.Tweening;
using UnityEngine;

/// <summary>
/// The travel agency: a small kiosk that stands on the real floor of the player's room, in its real size. This is the main
/// menu. On the first visit nobody is there, and a card over the keys asks the player to ring the bell.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class KioskView : MonoBehaviour
{
    // The rig puts the player's eyes at the origin of the scene when they arrive
    private const float Distance = 1.2f;
    private const float CounterBelowEyes = .31f;

    // The legs hang from the counter. The model has a fixed length, and they are stretched to the real floor.
    private const float LegsBelowCounter = .345f;
    private const float FeetHeight = .02f;
    private const float ModelLegs = .6f;
    private const float ShortestLegs = .25f;

    private const float GuideDelay = .26f;
    private const float CardDuration = .62f;
    private const float KeysSway = -2.6f;
    private const float KeysSwayDuration = .7f;
    private const float LampSway = 1.1f;
    private const float LampSwaySpeed = 1.1f;
    // Of the light from the lamp on the back wall, compared to the sun in space
    private const float LampPower = .1f;

    private static readonly int ModelSun = Shader.PropertyToID("_ModelSun");

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private Transform _legs;

    [SerializeField, Tooltip("With the soft shadows under them")]
    private Transform _feet;

    [SerializeField, Tooltip("Turns with the lamp that hangs from it")]
    private Transform _lampHook;

    [SerializeField]
    private Transform _bulb;

    [SerializeField, Tooltip("The box with the keys")]
    private Transform _keys;

    [SerializeField]
    private MachineKey _exploreKey;

    [SerializeField]
    private MachineKey _settingsKey;

    [SerializeField]
    private PaperTicket _ticket;

    [SerializeField]
    private KioskBellView _bell;

    [SerializeField]
    private KioskGuideView _guide;

    [SerializeField, Tooltip("Hangs over the keys until the guide is there")]
    private Transform _card;

    [SerializeField]
    private AudioClip _jumpSound;

    [SerializeField]
    private AudioClip _landSound;

    [SerializeField]
    private AudioClip _cardSound;

    private AudioSource _audioSource;
    private Vector3 _cardPlace;
    private Sequence _welcome;
    private Tween _sway;

    private KioskController _kioskController;
    private KioskModel _kioskModel;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _cardPlace = _card.localPosition;
        _kioskController = App.Get<KioskController>();
        _kioskModel = App.Get<KioskModel>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += OnStateChanged;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _kioskModel.OnGuideCalled += Welcome;
        _kioskModel.OnDeparting += SayGoodbye;
        _kioskModel.OnTicketPrinted += PrintTicket;
    }

    private void Start()
    {
        _exploreKey.OnPressed += _kioskController.Explore;
        _settingsKey.OnPressed += App.Get<MenuController>().ToggleSettings;
        _settingsKey.OnPressed += SwayKeys;
        _bell.OnRung += AnswerBell;

        UpdateKeys();
        _visuals.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _kioskModel.OnGuideCalled -= Welcome;
        _kioskModel.OnDeparting -= SayGoodbye;
        _kioskModel.OnTicketPrinted -= PrintTicket;
    }

    private bool IsHere => _playerStateModel.CurrentPlayerState == PlayerState.Intro;

    private void OnStateChanged(PlayerState state)
    {
        if (IsHere)
            SetUp();
        else if (_visuals.activeSelf)
            Leave();
    }

    private void Leave()
    {
        _welcome.Kill();
        _visuals.SetActive(false);
        UpdateKeys();
        Shader.SetGlobalVector(ModelSun, Vector4.zero);
    }

    private void SetUp()
    {
        _welcome.Kill();
        _visuals.SetActive(true);
        _ticket.PutBack();
        _exploreKey.Prepare(true);
        _settingsKey.Prepare(true);

        var isGuideThere = _kioskModel.IsGuideThere;
        _card.SetLocalPositionAndRotation(_cardPlace, Quaternion.identity);
        _card.gameObject.SetActive(!isGuideThere);
        _bell.SetWaiting(!isGuideThere);
        if (isGuideThere)
            _guide.Stand();
        else
            _guide.Hide();

        UpdateKeys();
    }

    private void LateUpdate()
    {
        if (!IsHere)
            return;

        StandOnFloor();
        _lampHook.localRotation = Quaternion.AngleAxis(LampSway * Mathf.Sin(Time.time * LampSwaySpeed), Vector3.forward);

        // The props have no real lights. They know one glowing thing at a time: here the lamp, in space the sun.
        Vector4 glow = _bulb.position;
        glow.w = LampPower;
        Shader.SetGlobalVector(ModelSun, glow);
    }

    /// <summary>The height of the floor changes when the player looks for a new place for the kiosk with the Meta button.</summary>
    private void StandOnFloor()
    {
        var floor = _playerRig.FloorHeight;
        var lowest = floor + FeetHeight + ShortestLegs + LegsBelowCounter;
        var counter = Mathf.Max(-CounterBelowEyes, lowest);
        transform.position = new Vector3(0, counter, Distance);
        _legs.localScale = new Vector3(1, (counter - LegsBelowCounter - FeetHeight - floor) / ModelLegs, 1);
        _feet.localPosition = Vector3.up * (floor - counter);
    }

    private void AnswerBell()
    {
        if (_kioskModel.IsGuideThere)
            _guide.Play(BotAnimation.Do_Hat_Gesture);
        else
            _kioskController.RingBell();
    }

    private void Welcome()
    {
        _bell.SetWaiting(false);
        UpdateKeys();
        _welcome = DOTween.Sequence()
            .AppendInterval(GuideDelay)
            .AppendCallback(() => _audioSource.PlayOneShot(_jumpSound))
            .Append(_guide.JumpUp())
            .AppendCallback(() =>
            {
                _guide.Play(BotAnimation.Do_Wave_Simple);
                _audioSource.PlayOneShot(_landSound);
                _audioSource.PlayOneShot(_cardSound);
            })
            .Append(DOVirtual.Float(0, 1, CardDuration, DropCard).SetEase(Ease.Linear))
            .AppendCallback(() =>
            {
                _card.gameObject.SetActive(false);
                UpdateKeys();
            })
            .SetLink(gameObject);
    }

    /// <summary>The card goes up off its hooks, over the counter, and falls behind it.</summary>
    private void DropCard(float time)
    {
        const float lift = .45f;
        var up = DOVirtual.EasedValue(0, 1, Mathf.Min(1, time / lift), Ease.OutCubic);
        var fall = Mathf.InverseLerp(lift, 1, time);
        var over = Mathf.Sin(fall * Mathf.PI / 2);
        _card.localPosition = _cardPlace + new Vector3(0, .20f * up - .42f * fall * fall, .36f * over - .02f * Mathf.Sin(Mathf.PI * up));
        _card.localRotation = Quaternion.AngleAxis(29 * fall, Vector3.right);
    }

    private void SayGoodbye()
    {
        _exploreKey.Rest(false, true);
        _guide.Play(BotAnimation.Do_Wave_Simple);
        UpdateKeys();
    }

    private void PrintTicket()
    {
        _ticket.Print();
        SwayKeys();
    }

    private void SwayKeys()
    {
        _sway.Kill();
        _sway = _keys.DOSway(KeysSway, KeysSwayDuration);
    }

    private void OnMenuChanged(MenuScreen screen) => UpdateKeys();

    private void UpdateKeys()
    {
        var isOpen = IsHere && !_kioskModel.IsDeparting && _menuModel.IsOpen;
        var isSettingsOpen = _menuModel.CurrentScreen == MenuScreen.Settings;
        var hasCard = _card.gameObject.activeSelf;
        _exploreKey.SetEnabled(isOpen && !hasCard);
        _settingsKey.SetEnabled(isOpen && !hasCard);
        _settingsKey.Rest(IsHere && isSettingsOpen, IsHere && isSettingsOpen);
        // The settings box hangs in front of the bell
        _bell.SetEnabled(isOpen && !isSettingsOpen);
    }
}
