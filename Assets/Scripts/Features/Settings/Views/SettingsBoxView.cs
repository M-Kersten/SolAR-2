using DG.Tweening;
using UnityEngine;

/// <summary>
/// A wooden box with a key for every setting. At the kiosk it lies flat under the roof, like an attic hatch, and swings
/// down on its straps. During a trip the robot takes the same box out of its backpack, on a rod.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class SettingsBoxView : MonoBehaviour
{
    // At the kiosk
    private const float StoredAngle = -88;
    // First the latch opens, and then it falls like a door of this size: slow at first, and it knocks when the sound is loudest
    private const float LatchAngle = 1.5f;
    private const float LatchDuration = .09f;
    private const float FallDuration = .36f;
    private const float FallCurve = 1.54f;
    // Somebody pulls it up, and at the end it clicks
    private const float PullUpDuration = .37f;
    private const float ClickAngle = 3;
    private const float ClickDuration = .06f;

    // From its hinge to its middle in metres, and per second how fast it comes to rest
    private const float Length = .337f;
    private const float Damping = 5;
    // In degrees per second
    private const float LandingPush = 75;
    private const float PressPush = -14;

    // The small board with the two ages is behind the box, and slides out under it. In metres and seconds
    private const float AgeKeysHidden = -.4f;
    private const float AgeKeysOut = -.541f;
    private const float AgeKeysDuration = .26f;
    /// <summary>First the box has to hang still.</summary>
    private const float AgeKeysDelay = .5f;

    /// <summary>In seconds. The key asks if the player is sure, and after this it is as it was.</summary>
    private const float AskDuration = 5;
    /// <summary>In seconds. A second press that comes sooner is the same press.</summary>
    private const float AskPause = .5f;
    private const string StartOverPrint = "start-over";
    private const string ErasePrint = "erase";

    // During a trip
    private const float Distance = 1.12f;
    private const float ReadableDistance = 1;
    private const float ShortestDistance = .6f;
    private const float RodAboveEyes = .235f;
    private const float HalfSize = .35f;
    private const float FlightDuration = .85f;
    private const float PackDuration = .32f;
    // Where to look for a free place, from straight ahead. The first one leaves room for the robot at the left.
    private static readonly float[] Angles = { 8, 35, -30, 60, -55, 90, -85 };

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
    private MachineKey _startOverKey;

    [SerializeField]
    private PropWords _startOverWords;

    [SerializeField]
    private MachineKey _doneKey;

    [SerializeField, Tooltip("How old the player is. Behind the box, until that is open")]
    private AgeKeysView _ageKeys;

    [SerializeField]
    private AudioClip _downSound;

    [SerializeField]
    private AudioClip _upSound;

    private AudioSource _audioSource;
    private Transform _tripParent;
    private Tween _movement;
    private Tween _slide;
    private readonly Swing _swing = new(Length, Damping);
    /// <summary>How far it is up under the roof, in degrees. It swings on top of that.</summary>
    private float _hatch;
    private bool _isOpen;
    /// <summary>When the key asked if the player is sure. Null when it didn't.</summary>
    private float? _askedAt;

    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private PassportController _passportController;
    private PassportModel _passportModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SettingsController _settingsController;
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _tripParent = transform.parent;
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        _passportController = App.Get<PassportController>();
        _passportModel = App.Get<PassportModel>();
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
            _soundKeys[i].OnPressed += GiveWay;
        }

        _vibrationKey.OnPressed += () => _settingsController.SetVibration(!_settingsModel.Vibration);
        _vibrationKey.OnPressed += GiveWay;
        _edgesKey.OnPressed += () => _settingsController.SetComfortVignette(!_settingsModel.ComfortVignette);
        _edgesKey.OnPressed += GiveWay;
        _ageKeys.OnPressed += GiveWay;
        _startOverKey.OnPressed += StartOver;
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
        _hatch = IsAtKiosk ? StoredAngle : 0;
        _swing.Rest();
        Hang(0);
        _rod.SetActive(!IsAtKiosk);
        _visuals.SetActive(IsAtKiosk);
        PutAgeKeys(AgeKeysHidden);
        SetKeysEnabled(false);
        ShowSettings();
        StopAsking();
    }

    private void Update()
    {
        if (Time.time > _askedAt + AskDuration)
            StopAsking();
    }

    /// <summary>
    /// Holding still is not enough for this key, and when there is something in the passport it asks first. An empty one has
    /// nothing to lose.
    /// </summary>
    private void StartOver()
    {
        GiveWay();
        if (_passportModel.IsStarted && _askedAt == null)
        {
            _askedAt = Time.time;
            _startOverWords.Show(ErasePrint);
            _startOverKey.Rest(false, true);
            return;
        }

        if (Time.time < _askedAt + AskPause)
            return;

        StopAsking();
        _passportController.StartOver();
    }

    private void StopAsking()
    {
        _askedAt = null;
        _startOverWords.Show(StartOverPrint);
        _startOverKey.Rest(false, false);
    }

    /// <summary>After the kiosk and the robot, because it hangs on them.</summary>
    private void LateUpdate()
    {
        if (_visuals.activeSelf)
            Hang(Time.deltaTime);
    }

    /// <summary>Lying under the roof it can't swing.</summary>
    private void Hang(float time)
    {
        var swing = _swing.Move(_box.position, transform.rotation, time);
        var isDown = 1 - Mathf.Clamp01(_hatch / StoredAngle);
        _box.localRotation = Quaternion.AngleAxis(_hatch, Vector3.right) * Quaternion.Slerp(Quaternion.identity, swing, isDown);
    }

    private void GiveWay() => _swing.Push(PressPush);

    private void SlideAgeKeys(bool isOut)
    {
        _slide.Kill();
        if (isOut)
            _ageKeys.Prepare();
        var start = _ageKeys.transform.localPosition.y;
        _slide = DOVirtual.Float(start, isOut ? AgeKeysOut : AgeKeysHidden, AgeKeysDuration, PutAgeKeys)
            .SetEase(isOut ? Ease.OutBack : Ease.InQuad)
            .SetDelay(isOut ? AgeKeysDelay : 0)
            .SetLink(gameObject);
    }

    private void PutAgeKeys(float height)
    {
        var place = _ageKeys.transform.localPosition;
        _ageKeys.transform.localPosition = new Vector3(place.x, height, place.z);
        // Behind the box nobody sees it, but it would still be drawn
        _ageKeys.gameObject.SetActive(height < AgeKeysHidden);
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        var isOpen = screen == MenuScreen.Settings;
        if (isOpen == _isOpen)
            return;

        _isOpen = isOpen;
        _movement.Kill();
        StopAsking();
        SetKeysEnabled(false);
        ShowSettings();
        if (!isOpen)
            SlideAgeKeys(false);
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
            _movement = DOTween.Sequence()
                .Append(Turn(StoredAngle + ClickAngle, PullUpDuration).SetEaseCarry())
                .Append(Turn(StoredAngle, ClickDuration).SetEase(Ease.InQuad))
                .SetLink(gameObject);
            return;
        }

        _swing.Rest();
        _movement = DOTween.Sequence()
            .Append(Turn(StoredAngle + LatchAngle, LatchDuration).SetEase(Ease.OutQuad))
            .Append(Turn(0, FallDuration).SetEase((time, duration, _, _) => Mathf.Pow(time / duration, FallCurve)))
            .AppendCallback(() =>
            {
                _swing.Push(LandingPush);
                SetKeysEnabled(true);
                SlideAgeKeys(true);
            })
            .SetLink(gameObject);
    }

    private Tween Turn(float angle, float duration) => DOTween.To(() => _hatch, value => _hatch = value, angle, duration);

    private void Bring()
    {
        var place = FindPlace();
        transform.PutIn(_botModel.Backpack, place.rotation);
        _hatch = 0;
        _swing.Rest();
        _visuals.SetActive(true);
        _botController.Bring(_handle, BotHand.Left);

        _movement = DOTween.Sequence()
            .Append(transform.DOFly(place, _playerRig.Camera.transform.position, FlightDuration, PropTweenExtensions.LittleSwing))
            .Join(transform.DOUnpack(FlightDuration))
            .AppendCallback(() =>
            {
                _audioSource.PlayOneShot(_upSound);
                SetKeysEnabled(true);
                SlideAgeKeys(true);
            })
            .SetLink(gameObject);
    }

    private void Stow()
    {
        _botController.PutAway(_handle);
        _movement = transform.DOPack(_botModel.Backpack, PackDuration)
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
        _ageKeys.SetEnabled(isEnabled);
        _startOverKey.SetEnabled(isEnabled);
        _doneKey.SetEnabled(isEnabled);
    }
}
