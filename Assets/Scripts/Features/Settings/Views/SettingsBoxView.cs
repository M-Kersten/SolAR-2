using DG.Tweening;
using UnityEngine;

/// <summary>
/// A wooden box with a key for every setting. At the kiosk it lies flat under the roof, like an attic hatch, and swings
/// down on its straps. During a trip the robot brings the same box on a rod.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class SettingsBoxView : MonoBehaviour
{
    // At the kiosk
    private const float StoredAngle = -88;
    private const float SwingDownDuration = .46f;
    private const float SwingUpDuration = .43f;
    private const float LandingSway = 7.5f;
    private const float LandingSwayDuration = 1.1f;

    // During a trip
    private const float Distance = 1.12f;
    private const float ReadableDistance = 1;
    private const float ShortestDistance = .6f;
    private const float RodAboveEyes = .235f;
    private const float HalfSize = .35f;
    private const float FlightDuration = .85f;
    private const float ArrivalSway = 3;
    private const float StowDuration = .14f;
    // Where to look for a free place, from straight ahead. The first one leaves room for the robot at the left.
    private static readonly float[] Angles = { 8, 35, -30, 60, -55, 90, -85 };

    private const float PressSway = -1.2f;
    private const float PressSwayDuration = .4f;

    public Transform Robot;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("Under the roof of the kiosk")]
    private Transform _kioskRail;

    [SerializeField, Tooltip("What the robot holds. The kiosk has its own")]
    private GameObject _rod;

    [SerializeField, Tooltip("The end of the rod on the player's left. The robot holds it with its left hand")]
    private Transform _handle;

    [SerializeField]
    private Transform _box;

    [SerializeField, Tooltip("From off to the loudest")]
    private MachineKey[] _soundKeys;

    [SerializeField]
    private RockerKey _vibrationKey;

    [SerializeField]
    private RockerKey _edgesKey;

    [SerializeField]
    private MachineKey _tutorialKey;

    [SerializeField]
    private MachineKey _doneKey;

    [SerializeField]
    private AudioClip _downSound;

    [SerializeField]
    private AudioClip _upSound;

    private AudioSource _audioSource;
    private Transform _tripParent;
    /// <summary>The only thing that moves the box, or a press that still makes it sway wins from putting it away.</summary>
    private Tween _movement;
    private bool _isOpen;

    private BotController _botController;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SettingsController _settingsController;
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _tripParent = transform.parent;
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _settingsController = App.Get<SettingsController>();
        _settingsModel = App.Get<SettingsModel>();

        _playerStateModel.OnStateChanged += PutInPlace;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _settingsModel.OnChanged += ShowSettings;
    }

    private void Start()
    {
        for (var i = 0; i < _soundKeys.Length; i++)
        {
            var volume = (float)i / LoudestKey;
            _soundKeys[i].OnPressed += () => _settingsController.SetVolume(volume);
            _soundKeys[i].OnPressed += () => Sway(PressSway);
        }

        _vibrationKey.OnPressed += () => _settingsController.SetVibration(!_settingsModel.Vibration);
        _vibrationKey.OnPressed += () => Sway(PressSway);
        _edgesKey.OnPressed += () => _settingsController.SetComfortVignette(!_settingsModel.ComfortVignette);
        _edgesKey.OnPressed += () => Sway(PressSway);
        _tutorialKey.OnPressed += App.Get<KioskController>().StartOver;
        _doneKey.OnPressed += App.Get<MenuController>().CloseSettings;

        PutInPlace(_playerStateModel.CurrentPlayerState);
        _visuals.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= PutInPlace;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _settingsModel.OnChanged -= ShowSettings;
    }

    private bool IsAtKiosk => _playerStateModel.CurrentPlayerState == PlayerState.Intro;
    private int LoudestKey => _soundKeys.Length - 1;

    private void PutInPlace(PlayerState state)
    {
        _movement.Kill();
        _isOpen = false;
        transform.SetParent(IsAtKiosk ? _kioskRail : _tripParent, false);
        transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
        transform.localScale = Vector3.one;
        _box.localRotation = IsAtKiosk ? Stored : Quaternion.identity;
        _rod.SetActive(!IsAtKiosk);
        _visuals.SetActive(IsAtKiosk);
        SetKeysEnabled(false);
        ShowSettings();
    }

    private static Quaternion Stored => Quaternion.AngleAxis(StoredAngle, Vector3.right);

    private void OnMenuChanged(MenuScreen screen)
    {
        var isOpen = screen == MenuScreen.Settings;
        if (isOpen == _isOpen)
            return;

        _isOpen = isOpen;
        _movement.Kill();
        SetKeysEnabled(false);
        ShowSettings();
        if (IsAtKiosk)
            Swing();
        else if (isOpen)
            Bring();
        else
            Stow();
    }

    private void Swing()
    {
        _audioSource.PlayOneShot(_isOpen ? _downSound : _upSound);
        if (!_isOpen)
        {
            _movement = _box.DOLocalRotateQuaternion(Stored, SwingUpDuration).SetEase(Ease.InOutCubic).SetLink(gameObject);
            return;
        }

        _movement = DOTween.Sequence()
            .Append(_box.DOLocalRotateQuaternion(Quaternion.identity, SwingDownDuration).SetEase(Ease.InCubic))
            .AppendCallback(() => SetKeysEnabled(true))
            .Append(_box.DOSway(LandingSway, LandingSwayDuration))
            .SetLink(gameObject);
    }

    private void Bring()
    {
        var place = FindPlace();
        transform.SetPositionAndRotation(Robot.position, place.rotation);
        transform.localScale = Vector3.zero;
        _box.localRotation = Quaternion.identity;
        _visuals.SetActive(true);
        _botController.HoldSettings(_handle, BotHand.Left);

        _movement = DOTween.Sequence()
            .Append(transform.DOFly(place, FlightDuration))
            .Join(transform.DOScale(1, FlightDuration * .6f).SetEase(Ease.OutQuad))
            .AppendCallback(() =>
            {
                _audioSource.PlayOneShot(_upSound);
                SetKeysEnabled(true);
            })
            .Append(_box.DOSway(ArrivalSway, LandingSwayDuration))
            .SetLink(gameObject);
    }

    private void Stow()
    {
        _botController.PutSettingsAway(_handle);
        _movement = transform.DOScale(0, StowDuration)
            .SetEase(Ease.InQuad)
            .OnComplete(() => _visuals.SetActive(false))
            .SetLink(gameObject);
    }

    /// <summary>In front of the player, or beside that when a planet would be in front of the box.</summary>
    private Pose FindPlace()
    {
        foreach (var angle in Angles)
        {
            var free = FreeDistance(angle);
            if (free >= ReadableDistance)
                return _playerRig.InFront(free, -RodAboveEyes, angle);
        }

        return _playerRig.InFront(Mathf.Max(ShortestDistance, FreeDistance(Angles[0])), -RodAboveEyes, Angles[0]);
    }

    private float FreeDistance(float angle)
    {
        var direction = Quaternion.AngleAxis(angle, Vector3.up) * _playerRig.FlatForward;
        return _playerRig.FreeDistance(direction, Distance, HalfSize, Robot);
    }

    private void Sway(float degrees)
    {
        _movement.Kill();
        _movement = _box.DOSway(degrees, PressSwayDuration);
    }

    private void ShowSettings()
    {
        // A volume from an older version can lie between two keys. A soft one must not turn into "Off".
        var volume = _settingsModel.Volume;
        var level = volume > 0 ? Mathf.Clamp(Mathf.RoundToInt(volume * LoudestKey), 1, LoudestKey) : 0;
        for (var i = 0; i < _soundKeys.Length; i++)
            _soundKeys[i].Rest(i == level, _isOpen && i > 0 && i <= level);

        _vibrationKey.Rest(_settingsModel.Vibration, _isOpen && _settingsModel.Vibration);
        _edgesKey.Rest(_settingsModel.ComfortVignette, _isOpen && _settingsModel.ComfortVignette);
    }

    private void SetKeysEnabled(bool isEnabled)
    {
        foreach (var key in _soundKeys)
            key.SetEnabled(isEnabled);

        _vibrationKey.SetEnabled(isEnabled);
        _edgesKey.SetEnabled(isEnabled);
        _tutorialKey.SetEnabled(isEnabled);
        _doneKey.SetEnabled(isEnabled);
    }
}
