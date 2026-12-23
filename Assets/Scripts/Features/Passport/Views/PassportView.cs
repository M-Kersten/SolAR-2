using System;
using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The pause menu: a leather travel case with keys at the right and the player's stamps at the left. Closed it floats above
/// the player's wrist. When it opens, it flies to a place in front of them and stays there, so both hands are free.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(PassportWristView))]
public class PassportView : MonoBehaviour
{
    // In front of the player. Meta advises against panels between 50 and 80 cm, so it is a bit closer than that
    private const float Distance = .455f;
    private const float ShortestDistance = .3f;
    private const float Drop = .165f;
    private const float LeanBack = 19;
    private const float FreeRadius = .16f;

    // Closed
    private const float WristSize = .42f;
    private const float HalfWidth = .069f;
    private const float ClosedAngle = -180;
    private const float AppearDuration = .14f;
    /// <summary>Where it goes when there is no hand to go to.</summary>
    private const float PocketDistance = .3f;
    private const float PocketDrop = .5f;

    private const float OpenDuration = .42f;
    private const float CoverDelay = .15f;
    private const float CloseDuration = .38f;
    private const float CoverCloseDuration = .26f;
    private const float CloseDelay = .13f;
    /// <summary>How far it comes to the player on its way.</summary>
    private const float FlightDepth = .05f;

    private const float ArrivalSway = 1.2f;
    private const float PressSway = 1.7f;
    private const float StampSway = 4;
    private const float SwayDuration = .42f;
    private const float StampSwayDuration = .62f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("Both halves. It rocks when the player presses a key")]
    private Transform _case;

    [SerializeField]
    private Transform _cover;

    [SerializeField, Tooltip("On the closed passport")]
    private PropButton _wristTarget;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField]
    private MachineKey _continueKey;

    [SerializeField, Tooltip("On a planet")]
    private MachineKey _toSpaceKey;

    [SerializeField, Tooltip("In space, at the same place")]
    private MachineKey _moveSunKey;

    [SerializeField, Tooltip("Closes that place when there is nothing to choose")]
    private GameObject _blankPlate;

    [SerializeField]
    private MachineKey _settingsKey;

    [SerializeField]
    private MachineKey _toKioskKey;

    [SerializeField]
    private PropWords _namePlate;

    [SerializeField]
    private PassportPagesView _pages;

    [SerializeField]
    private PassportStampView _stamp;

    [SerializeField]
    private AudioClip _openSound;

    [SerializeField]
    private AudioClip _closeSound;

    private AudioSource _audioSource;
    private PassportWristView _wrist;
    private MachineKey[] _keys;
    private Tween _movement;
    private Tween _sway;
    /// <summary>Kept while the settings box is there, so the passport comes back to the same place.</summary>
    private (Pose Pose, float Size)? _place;
    private float _coverAngle;
    private float _appeared;
    private bool _isOpen;
    private bool _isOnWrist;

    private MenuController _menuController;
    private MenuModel _menuModel;
    private PassportController _passportController;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _wrist = GetComponent<PassportWristView>();
        _keys = new[] { _continueKey, _toSpaceKey, _moveSunKey, _settingsKey, _toKioskKey };
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _passportController = App.Get<PassportController>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _menuModel.OnScreenChanged += OnMenuChanged;
        _playerStateModel.OnStateChanged += Hide;
    }

    private void Start()
    {
        var playerState = App.Get<PlayerStateController>();
        _continueKey.OnPressed += _menuController.Close;
        _settingsKey.OnPressed += _menuController.OpenSettings;
        _toSpaceKey.OnPressed += () => Leave(playerState.BackToSpace);
        _moveSunKey.OnPressed += () => Leave(playerState.MoveSolarSystem);
        _toKioskKey.OnPressed += () => Leave(playerState.BackToMainMenu);
        foreach (var key in _keys)
            key.OnPressed += () => Sway(PressSway, SwayDuration);

        _wristTarget.IgnoreHand(InteractorHandedness.Left);
        _wristTarget.OnPointedAtChanged += isPointedAt => _glow.IsPointedAt = isPointedAt;
        _wristTarget.OnPressed += _menuController.OpenPause;

        Hide(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _playerStateModel.OnStateChanged -= Hide;
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        var isOpen = screen == MenuScreen.Pause;
        if (isOpen && !_isOpen)
            Open();
        else if (!isOpen && _isOpen)
            Close();

        if (screen == MenuScreen.None)
            _place = null;
    }

    /// <summary>The player goes somewhere else, and the view is black: no time for movements.</summary>
    private void Hide(PlayerState state)
    {
        _movement.Kill();
        _isOpen = false;
        _place = null;
        Interrupt();
        _appeared = 0;
        ShowOnWrist(false);
        TurnCover(ClosedAngle);
        _visuals.SetActive(false);
    }

    /// <summary>Everything that needs the open passport stops.</summary>
    private void Interrupt()
    {
        SetKeysEnabled(false);
        _pages.SetEnabled(false);
        _pages.Settle();
        _stamp.PutAway();
    }

    private void Update()
    {
        if (_isOpen || _movement.IsActive())
            return;

        var isOnWrist = _menuController.CanPause && !_menuModel.IsOpen && _wrist.IsLookedAt(_isOnWrist);
        if (isOnWrist != _isOnWrist)
            ShowOnWrist(isOnWrist);

        _appeared = Mathf.MoveTowards(_appeared, isOnWrist ? 1 : 0, Time.deltaTime / AppearDuration);
        _visuals.SetActive(_appeared > 0);
        if (_appeared > 0)
            Put(OnWrist(), WristSize * Mathf.SmoothStep(0, 1, _appeared));
    }

    private void ShowOnWrist(bool isOnWrist)
    {
        _isOnWrist = isOnWrist;
        _wristTarget.SetEnabled(isOnWrist);
        _glow.IsWaiting = isOnWrist;
    }

    private void Open()
    {
        _isOpen = true;
        _movement.Kill();
        ShowOnWrist(false);
        _place ??= FindPlace();
        if (!_visuals.activeSelf)
        {
            _visuals.SetActive(true);
            Put(OnWrist(), 0);
        }

        PrepareKeys();
        if (IsStampDue)
            _pages.OpenAt(_passportModel.Waiting);

        _audioSource.PlayOneShot(_openSound);
        var (pose, size) = _place.Value;
        _movement = DOTween.Sequence()
            .Insert(0, Fly(() => (pose, size), OpenDuration))
            .Insert(CoverDelay, DOVirtual.Float(_coverAngle, 0, OpenDuration, TurnCover).SetEase(Ease.OutCubic))
            .OnComplete(Arrive)
            .SetLink(gameObject);
    }

    private void Arrive()
    {
        _movement = null;
        Sway(ArrivalSway, SwayDuration);
        SetKeysEnabled(true);
        if (IsStampDue)
            _stamp.Bring(_passportModel.Waiting.StampAngle, StampPage);
        else
            _pages.SetEnabled(true);
    }

    /// <summary>The guide comes along in space. On a planet it is busy with other things.</summary>
    private bool IsStampDue => _passportModel.Waiting != null && _playerStateModel.CurrentPlayerState == PlayerState.Space;

    private void StampPage()
    {
        var trip = _passportModel.Waiting;
        _passportController.FinishStamp();
        Sway(StampSway, StampSwayDuration);
        _pages.Stamp(trip);
        _pages.SetEnabled(true);
    }

    private void Close()
    {
        _isOpen = false;
        _movement.Kill();
        Interrupt();
        _audioSource.PlayOneShot(_closeSound);
        _movement = DOTween.Sequence()
            .Insert(0, DOVirtual.Float(_coverAngle, ClosedAngle, CoverCloseDuration, TurnCover).SetEase(Ease.InCubic))
            .Insert(CloseDelay, Fly(BackToHand, CloseDuration))
            .OnComplete(() =>
            {
                _movement = null;
                // Without a hand it disappeared in the pocket. On the wrist it stays as long as the player looks at it.
                _appeared = _wrist.TryGetPlace(out _) ? 1 : 0;
            })
            .SetLink(gameObject);
    }

    /// <summary>The view turns black in a moment, so nothing else can be chosen.</summary>
    private void Leave(Action leave)
    {
        SetKeysEnabled(false);
        _pages.SetEnabled(false);
        leave();
    }

    private void PrepareKeys()
    {
        var state = _playerStateModel.CurrentPlayerState;
        _toSpaceKey.gameObject.SetActive(state == PlayerState.Surface);
        _moveSunKey.gameObject.SetActive(state == PlayerState.Space);
        _blankPlate.SetActive(state == PlayerState.Placing);
        foreach (var key in _keys)
            key.Prepare(true);

        if (state == PlayerState.Surface)
            _namePlate.Show("passport-on-planet", _planetModel.CurrentPlanetInfo);
        else
            _namePlate.Show(state == PlayerState.Space ? "passport-in-space" : "passport-at-home");
    }

    private void SetKeysEnabled(bool isEnabled)
    {
        foreach (var key in _keys)
            key.SetEnabled(isEnabled);
    }

    /// <summary>
    /// In front of the player and a bit below their eyes. It is closer when a planet or the robot would be in front of it,
    /// and then also smaller, so its words always look as big.
    /// </summary>
    private (Pose, float) FindPlace()
    {
        var ahead = (_playerRig.InFront(Distance, Drop).position - _playerRig.Camera.transform.position).normalized;
        var free = _playerRig.FreeDistance(ahead, Distance, FreeRadius, _playerRig.transform);
        var size = Mathf.Max(ShortestDistance, free) / Distance;
        var place = _playerRig.InFront(Distance * size, Drop * size);
        place.rotation *= Quaternion.Euler(LeanBack, 0, 0);
        return (place, size);
    }

    private (Pose, float) BackToHand() => (OnWrist(), _wrist.TryGetPlace(out _) ? WristSize : 0);

    /// <summary>The place of the hinge, so that the middle of the closed passport is above the wrist.</summary>
    private Pose OnWrist()
    {
        if (!_wrist.TryGetPlace(out var middle))
            middle = _playerRig.InFront(PocketDistance, PocketDrop).position;

        var rotation = Quaternion.LookRotation(middle - _playerRig.Camera.transform.position);
        return new Pose(middle + rotation * Vector3.left * (HalfWidth * WristSize), rotation);
    }

    /// <summary>The end can move, because the player's hand does.</summary>
    private Tween Fly(Func<(Pose Pose, float Size)> end, float duration)
    {
        var start = transform.GetWorldPose();
        var startSize = transform.localScale.x;
        return DOVirtual.Float(0, 1, duration, time =>
        {
            var (pose, size) = end();
            var rotation = Quaternion.Slerp(start.rotation, pose.rotation, time);
            var nearer = rotation * Vector3.back * (FlightDepth * Mathf.Sin(time * Mathf.PI));
            Put(new Pose(Vector3.Lerp(start.position, pose.position, time) + nearer, rotation), Mathf.Lerp(startSize, size, time));
        }).SetEase(Ease.InOutCubic);
    }

    private void Put(Pose pose, float size)
    {
        transform.SetPositionAndRotation(pose.position, pose.rotation);
        transform.localScale = Vector3.one * size;
    }

    /// <summary>0 is open. It turns towards the player.</summary>
    private void TurnCover(float angle)
    {
        _coverAngle = angle;
        _cover.localRotation = Quaternion.Euler(0, angle, 0);
        _pages.SetCoverOpen(angle > ClosedAngle / 2);
    }

    private void Sway(float degrees, float duration)
    {
        _sway.Kill();
        _sway = _case.DOSway(degrees, duration);
    }
}
