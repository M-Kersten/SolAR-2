using System;
using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The pause menu: a leather travel case with keys at the right, and the story and the player's stamps at the left, on paper that
/// is twice as wide as the case. Closed it floats above the player's wrist. When it opens, it flies to a place in front of them
/// and stays there, so both hands are free. As long as the guide shows the first lesson, the keys are folded away behind it.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(PassportWristView))]
public class PassportView : MonoBehaviour
{
    // Closed
    private const float WristSize = .42f;
    private const float HalfWidth = JournalView.HalfWidth / 2;
    private const float AppearDuration = .18f;
    /// <summary>It pops up a bit too large. 1.7 would be a tenth too large.</summary>
    private const float AppearOvershoot = 1.2f;
    /// <summary>It hangs on a strap, so it comes after the hand. Per second.</summary>
    private const float FollowSpeed = 20;

    private const float OpenDuration = .42f;
    private const float CoverDelay = .15f;
    /// <summary>The outer half of the paper comes after the cover, when that is almost open.</summary>
    private const float UnfoldDelay = .47f;
    private const float UnfoldDuration = .34f;
    // The cover is heavy: it falls open, comes back once and lies still. In degrees and seconds
    private const float CoverFalls = .55f;
    private const float KnockAngle = 4.5f;
    private const float KnockDuration = .17f;
    private const float CloseDuration = .38f;
    private const float FoldDuration = .2f;
    private const float CoverCloseDelay = .13f;
    private const float CoverCloseDuration = .26f;
    private const float CloseDelay = .24f;
    // The keys come from behind the paper
    private const float KeysDelay = .7f;
    private const float KeysDuration = .7f;
    private const float KeysOvershoot = .7f;
    /// <summary>Of the half with the keys, in metres.</summary>
    private const float KeysThickness = .013f;
    // From the middle of what is open to the hinge, in metres
    private const float HingeWithKeys = JournalView.HalfWidth / 2;
    private const float HingeWithoutKeys = JournalView.HalfWidth;
    /// <summary>How far it comes to the player on its way.</summary>
    private const float FlightDepth = .05f;

    // The case hangs in the air. From its top to its middle in metres, and per second how fast it comes to rest
    private const float Length = .1f;
    private const float Damping = 7;
    // Pushes, in degrees per second
    private const float CoverPush = 24;
    private const float ClosePush = -25;
    private const float PressPush = -29;
    private const float StampPush = -62;
    // It also gives way: 1 millimetre for a key, 9 for the stamp. In metres per second
    private const float GiveSpeed = 20;
    private const float GiveDamping = .35f;
    private const float PressAway = .035f;
    private const float StampAway = .3f;
    private const float CloseBuzz = .25f;
    private const float CloseBuzzDuration = .03f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("All of it. It rocks when the player presses a key")]
    private Transform _case;

    [SerializeField, Tooltip("The side with the paper. Closed it is the cover")]
    private JournalView _journal;

    [SerializeField, Tooltip("The half with the keys")]
    private Transform _keySide;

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
    private FirstLessonView _firstLesson;

    [SerializeField]
    private AudioClip _openSound;

    [SerializeField]
    private AudioClip _closeSound;

    private AudioSource _audioSource;
    private PassportWristView _wrist;
    private MachineKey[] _keys;
    private Tween _movement;
    private Tween _knock;
    private readonly Swing _swing = new(Length, Damping);
    private readonly Spring _give = new(GiveSpeed, GiveDamping);
    private Pose _followed;
    private bool _isFollowing;
    /// <summary>Kept while the settings box is there, so the passport comes back to the same place.</summary>
    private (Pose Pose, float Size)? _place;
    private float _hinge = HingeWithKeys;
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
            key.OnPressed += () => Push(PressPush, PressAway);

        _pages.OnStampDry += BringPhoto;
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
        // The player rather does something else, and that is fine
        if (screen is not (MenuScreen.Pause or MenuScreen.Lesson))
            _passportController.FinishFirstLesson();
    }

    /// <summary>The player goes somewhere else, and the view is black: no time for movements.</summary>
    private void Hide(PlayerState state)
    {
        _movement.Kill();
        _knock.Kill();
        _swing.Rest();
        _give.Jump(Vector3.zero);
        _isOpen = false;
        _isFollowing = false;
        _place = null;
        Interrupt();
        _appeared = 0;
        ShowOnWrist(false);
        _passportController.FinishFirstLesson();
        FoldKeys(0);
        _journal.Fold(JournalView.Closed);
        TurnCover(JournalView.Closed);
        _visuals.SetActive(false);
    }

    /// <summary>Everything that needs the open passport stops.</summary>
    private void Interrupt()
    {
        SetKeysEnabled(false);
        _pages.SetEnabled(false);
        _pages.Settle();
        // After that, because the ink is suddenly dry and he would come with the photo
        _firstLesson.Stop();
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
        if (_appeared <= 0)
        {
            _isFollowing = false;
            return;
        }

        var ease = isOnWrist ? Ease.OutBack : Ease.InOutSine;
        Put(FollowHand(), WristSize * DOVirtual.EasedValue(0, 1, _appeared, ease, AppearOvershoot));
    }

    /// <summary>A bit behind the hand. What hangs on the strap then leans by itself, see LateUpdate.</summary>
    private Pose FollowHand()
    {
        var hand = OnWrist();
        var step = _isFollowing ? Smoothing.Step(FollowSpeed) : 1;
        _followed.position = Vector3.Lerp(_followed.position, hand.position, step);
        _followed.rotation = Quaternion.Slerp(_followed.rotation, hand.rotation, step);
        _isFollowing = true;
        return _followed;
    }

    private void LateUpdate()
    {
        if (!_visuals.activeSelf)
            return;

        _give.Move(Vector3.zero, Time.deltaTime);
        _case.localPosition = Vector3.forward * _give.Value.z;
        _case.localRotation = _swing.Move(transform.position, transform.rotation, Time.deltaTime);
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
        _knock.Kill();
        ShowOnWrist(false);
        if (_place == null)
        {
            _place = PassportPlace.InFrontOf(_playerRig);
            _pages.OpenAtStory(Vector3.ProjectOnPlane(_place.Value.Pose.forward, Vector3.up));
        }

        if (!_visuals.activeSelf)
        {
            _visuals.SetActive(true);
            _swing.Rest();
            Put(OnWrist(), 0);
        }

        PrepareKeys();
        if (IsStampDue)
        {
            _pages.OpenAt(_passportModel.Waiting);
            _passportController.StartFirstLesson();
        }

        var isKeyless = _passportModel.IsFirstLesson;
        FoldKeys(isKeyless ? JournalView.Closed : 0);
        _hinge = isKeyless ? HingeWithoutKeys : HingeWithKeys;
        _audioSource.PlayOneShot(_openSound);
        _movement = DOTween.Sequence()
            .Insert(0, Fly(InFront, OpenDuration))
            .Insert(CoverDelay, DOVirtual.Float(_journal.Angle, 0, OpenDuration, TurnCover).SetEase(FallOpen))
            .InsertCallback(CoverDelay + OpenDuration, KnockCover)
            .Insert(UnfoldDelay, DOVirtual.Float(_journal.FoldAngle, 0, UnfoldDuration, _journal.Fold).SetEase(Ease.InOutSine))
            .OnComplete(Arrive)
            .SetLink(gameObject);
    }

    /// <summary>A hand starts it, and past the top it falls.</summary>
    private static float FallOpen(float time, float duration, float overshoot, float period)
    {
        var part = time / duration;
        return Mathf.Lerp(Mathf.SmoothStep(0, 1, part), part * part, CoverFalls);
    }

    private void KnockCover()
    {
        Push(CoverPush, 0);
        _knock = DOVirtual.Float(0, 1, KnockDuration, time => TurnCover(-KnockAngle * Mathf.Sin(Mathf.PI * time) * (1 - time)))
            .SetEase(Ease.Linear)
            .SetLink(gameObject);
    }

    private void Arrive()
    {
        _movement = null;
        _pages.Flutter();
        SetKeysEnabled(!_passportModel.IsFirstLesson);
        if (IsStampDue)
            _stamp.Bring(_passportModel.Waiting.StampAngle, StampPage);
        else if (_passportModel.IsFirstLesson)
            FinishFirstLesson();
        else
            _pages.SetEnabled(true);
    }

    /// <summary>The player is back from their first lesson, and gets the rest of the passport.</summary>
    private void FinishFirstLesson()
    {
        _firstLesson.ShowWhereItStays();
        _passportController.FinishFirstLesson();
        _movement = DOTween.Sequence()
            .AppendInterval(KeysDelay)
            .AppendCallback(() => _audioSource.PlayOneShot(_openSound))
            .Append(DOVirtual.Float(JournalView.Closed, 0, KeysDuration, FoldKeys).SetEase(Ease.OutBack, KeysOvershoot))
            .Join(DOVirtual.Float(_hinge, HingeWithKeys, KeysDuration, MoveHinge).SetEase(Ease.InOutSine))
            .OnComplete(() =>
            {
                _movement = null;
                Push(CoverPush, 0);
                SetKeysEnabled(true);
                _pages.SetEnabled(true);
            })
            .SetLink(gameObject);
    }

    private void MoveHinge(float hinge)
    {
        _hinge = hinge;
        var (pose, size) = InFront();
        Put(pose, size);
    }

    /// <summary>The place of the hinge, so that the middle of what is open is in front of the player.</summary>
    private (Pose, float) InFront()
    {
        var (pose, size) = _place.Value;
        return (new Pose(pose.position + pose.rotation * Vector3.right * (_hinge * size), pose.rotation), size);
    }

    /// <summary>Around the hinge, and away from the player. 0 is beside the paper, and at -180 the keys are behind it.</summary>
    private void FoldKeys(float angle)
    {
        var turn = Quaternion.Euler(0, angle, 0);
        var hinge = Vector3.forward * KeysThickness;
        _keySide.SetLocalPositionAndRotation(hinge - turn * hinge, turn);
        _keySide.gameObject.SetActive(angle > JournalView.Closed);
    }

    /// <summary>The guide comes along in space. On a planet it is busy with other things.</summary>
    private bool IsStampDue => _passportModel.Waiting != null && _playerStateModel.CurrentPlayerState == PlayerState.Space;

    private void StampPage()
    {
        var trip = _passportModel.Waiting;
        _passportController.FinishStamp();
        Push(StampPush, StampAway);
        _pages.Stamp(trip);
        _pages.SetEnabled(!_passportModel.IsFirstLesson);
    }

    private void BringPhoto()
    {
        if (_passportModel.IsFirstLesson)
            _firstLesson.Offer();
        else
            _pages.ShowPhoto();
    }

    private void Close()
    {
        _isOpen = false;
        _movement.Kill();
        _knock.Kill();
        Interrupt();
        _audioSource.PlayOneShot(_closeSound);
        _movement = DOTween.Sequence()
            .Insert(0, DOVirtual.Float(_journal.FoldAngle, JournalView.Closed, FoldDuration, _journal.Fold).SetEase(Ease.InOutSine))
            .Insert(CoverCloseDelay, DOVirtual.Float(_journal.Angle, JournalView.Closed, CoverCloseDuration, TurnCover).SetEase(Ease.InCubic))
            .InsertCallback(CoverCloseDelay + CoverCloseDuration, () =>
            {
                Push(ClosePush, 0);
                _playerRig.Vibrate(CloseBuzz, CloseBuzzDuration);
            })
            .Insert(CloseDelay, Fly(BackToHand, CloseDuration))
            .OnComplete(() =>
            {
                _movement = null;
                _isFollowing = false;
                FoldKeys(0);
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

    private (Pose, float) BackToHand() => (OnWrist(), _wrist.TryGetPlace(out _) ? WristSize : 0);

    /// <summary>The place of the hinge, so that the middle of the closed passport is above the wrist.</summary>
    private Pose OnWrist()
    {
        if (!_wrist.TryGetPlace(out var middle))
            middle = PassportPlace.PocketOf(_playerRig);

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
        _journal.Turn(angle);
        _pages.SetCoverOpen(angle > JournalView.Closed / 2);
    }

    /// <param name="swing">In degrees per second, to the player</param>
    /// <param name="away">In metres per second</param>
    private void Push(float swing, float away)
    {
        _swing.Push(swing);
        _give.Push(Vector3.forward * away);
    }
}
