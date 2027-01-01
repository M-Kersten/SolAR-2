using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A screen with something to read, that rolls down from a rod. The guide takes it out of its backpack and holds it. What is on it,
/// and what the keys below it do, is up to who inherits from this.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public abstract class RolledScreenView : MonoBehaviour
{
    // In metres
    private const float Distance = 1.25f;
    private const float ReadableDistance = 1.05f;
    private const float ShortestDistance = .75f;
    private const float RodAboveEyes = .25f;
    private const float HalfSize = .5f;
    // What the sun and the orbits must not cover, from the middle of the rod. The robot is at the left of it
    private static readonly Rect Screen = Rect.MinMaxRect(-.6f, -.77f, .6f, .05f);
    // Where to look for a free place, from straight ahead. The first one leaves room for the robot at the left.
    private static readonly float[] Angles = { 7, 30, -25, 45, -40, 60, -55, 80, -75, 100, -95 };

    // In seconds
    private const float FlightDuration = .9f;
    private const float UnrollDuration = .8f;
    private const float RollUpDuration = .35f;
    private const float StowDuration = .4f;

    private const float ArrivalSway = 2.5f;
    private const float ArrivalSwayDuration = 1.1f;
    private const float PressSway = -1.6f;
    private const float PressSwayDuration = .4f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("The end of the rod on the player's left. The robot holds it with its left hand")]
    private Transform _handle;

    [SerializeField]
    private LessonPrints _prints;

    [SerializeField]
    private Renderer _paper;

    [SerializeField]
    private Transform _roll;

    [SerializeField]
    private Transform _bar;

    [SerializeField, Tooltip("Hangs on the bar, with the keys")]
    private Transform _box;

    [SerializeField]
    private AudioClip _unrollSound;

    [SerializeField]
    private AudioClip _rollUpSound;

    private AudioSource _audioSource;
    private PosterPaper _sheet;
    private Tween _sway;
    private Coroutine _movement;
    private bool _isOpen;
    private float _tellsUntil;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private MenuModel _menuModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    /// <summary>The menu that this screen belongs to.</summary>
    protected abstract MenuScreen Menu { get; }
    protected abstract MachineKey[] Keys { get; }
    protected LessonPrints Prints => _prints;
    protected Renderer Paper => _paper;

    /// <summary>Puts the words on the paper, while it is still rolled up.</summary>
    protected abstract void Prepare();

    /// <summary>The guide tells what is on it, as soon as the player can read it.</summary>
    protected abstract IEnumerator Tell();

    protected virtual void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _sheet = new PosterPaper(_paper, _roll, _bar);
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _menuModel = App.Get<MenuModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _menuModel.OnScreenChanged += OnMenuChanged;
        _playerStateModel.OnStateChanged += Hide;
    }

    protected virtual void Start()
    {
        Hide(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _playerStateModel.OnStateChanged -= Hide;
        _sheet.Release();
    }

    /// <summary>The player goes somewhere else, and the view is black: no time for movements.</summary>
    private void Hide(PlayerState state)
    {
        _isOpen = false;
        Interrupt();
        ClearView(false);
        _visuals.SetActive(false);
    }

    /// <summary>What still moves stops where it is.</summary>
    protected virtual void Interrupt()
    {
        SetKeysEnabled(false);
        FallSilent();
        transform.DOKill();
        _sway.Kill();
        StopTelling();
    }

    /// <summary>He can still be busy with the first words.</summary>
    protected void StopTelling() => Stop(_movement);

    protected void Stop(Coroutine routine)
    {
        if (routine != null)
            StopCoroutine(routine);
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        var isOpen = screen == Menu;
        if (isOpen == _isOpen)
            return;

        _isOpen = isOpen;
        Interrupt();
        _movement = StartCoroutine(isOpen ? Bring() : Stow());
    }

    private IEnumerator Bring()
    {
        Prepare();
        _sheet.SetOpen(0);
        _box.localRotation = Quaternion.identity;

        var place = FindPlace();
        transform.SetPositionAndRotation(_botModel.Backpack.position, place.rotation);
        transform.localScale = Vector3.zero;
        _visuals.SetActive(true);
        _botController.Bring(_handle, BotHand.Left);
        yield return DOTween.Sequence().SetTarget(transform).SetLink(gameObject)
            .Append(transform.DOFly(place, _playerRig.Camera.transform.position, FlightDuration))
            .Join(transform.DOScale(1, FlightDuration * .6f).SetEase(Ease.OutQuad))
            .WaitForCompletion();
        yield return new WaitWhile(() => _prints.IsPrinting);

        ClearView(true);
        _audioSource.PlayOneShot(_unrollSound);
        OnUnroll();
        yield return Unroll(1, UnrollDuration, Ease.OutCubic);

        SetKeysEnabled(true);
        Sway(ArrivalSway, ArrivalSwayDuration);
        yield return new WaitWhile(() => IsTelling);
        yield return Tell();
    }

    /// <summary>The paper comes down.</summary>
    protected virtual void OnUnroll()
    {
    }

    protected bool IsTelling => Time.time < _tellsUntil;

    /// <summary>With the words low in the view.</summary>
    protected void Say(DialogItem dialog)
    {
        _dialogController.Talk(dialog);
        _tellsUntil = Time.time + _dialogController.VoiceLeft;
    }

    /// <summary>What he tells is on the screen already.</summary>
    protected void Tell(AudioClip voice)
    {
        if (voice == null)
            return;

        _dialogController.Tell(voice);
        _tellsUntil = Time.time + _dialogController.VoiceLeft;
    }

    /// <summary>Only while he tells about this screen: nothing that somebody says after it is cut off.</summary>
    protected void FallSilent()
    {
        if (IsTelling)
            _dialogController.FallSilent();
        _tellsUntil = 0;
    }

    private IEnumerator Stow()
    {
        _audioSource.PlayOneShot(_rollUpSound);
        yield return Unroll(0, RollUpDuration, Ease.InOutQuad);

        ClearView(false);
        _botController.PutAway(_handle);
        var start = transform.position;
        var size = transform.localScale.x;
        // The robot flies away with it
        yield return DOVirtual.Float(0, 1, StowDuration, time =>
        {
            transform.position = Vector3.Lerp(start, _botModel.Backpack.position, time);
            transform.localScale = Vector3.one * (size * (1 - time));
        }).SetEase(Ease.InQuad).SetTarget(transform).SetLink(gameObject).WaitForCompletion();

        _visuals.SetActive(false);
    }

    private YieldInstruction Unroll(float open, float duration, Ease ease)
    {
        return _sheet.Unroll(open, duration).SetEase(ease).SetTarget(transform).SetLink(gameObject).WaitForCompletion();
    }

    protected void SetKeysEnabled(bool isEnabled)
    {
        foreach (var key in Keys)
            key.SetEnabled(isEnabled);
    }

    /// <summary>The player pushes against what hangs on the bar.</summary>
    protected void Push() => Sway(PressSway, PressSwayDuration);

    private void Sway(float degrees, float duration)
    {
        _sway.Kill();
        _sway = _box.DOSway(degrees, duration);
    }

    /// <summary>In front of the player, or beside that when the sun or a planet would be in front of the screen.</summary>
    private Pose FindPlace()
    {
        foreach (var angle in Angles)
        {
            var free = FreeDistance(angle);
            var place = _playerRig.InFront(free, -RodAboveEyes, angle);
            if (free >= ReadableDistance && !IsSunInFrontOf(place))
                return place;
        }

        return _playerRig.InFront(Mathf.Max(ShortestDistance, FreeDistance(Angles[0])), -RodAboveEyes, Angles[0]);
    }

    /// <summary>The orbits of the planets leave when they would run through the words.</summary>
    private void ClearView(bool isClear)
    {
        // There are no planets around the player at the kiosk
        if (_placementModel.Light == null || !_placementModel.Light.TryGetComponent<SolarSystemView>(out var solarSystem))
            return;

        if (isClear)
            solarSystem.HangScreen(transform, Screen);
        else
            solarSystem.RemoveScreen();
    }

    private float FreeDistance(float angle)
    {
        var robot = _botModel.Backpack.GetComponentInParent<RetrobotView>().transform;
        var direction = Quaternion.AngleAxis(angle, Vector3.up) * _playerRig.FlatForward;
        return _playerRig.FreeDistance(direction, Distance, HalfSize, robot);
    }

    /// <summary>The sun can't be touched any more when it has its place, so the player rig doesn't find it in the way.</summary>
    private bool IsSunInFrontOf(Pose place)
    {
        if (_playerStateModel.CurrentPlayerState != PlayerState.Space
            || !_placementModel.Light.TryGetComponent<SolarPlacementView>(out var sun))
        {
            return false;
        }

        // Seen from the screen, and the player is on the side of -Z
        var toScreen = Quaternion.Inverse(place.rotation);
        var eyes = toScreen * (_playerRig.Camera.transform.position - place.position);
        var middle = toScreen * (sun.transform.position - place.position);
        var depth = Mathf.InverseLerp(eyes.z, 0, middle.z);
        if (depth <= 0 || middle.z > sun.Radius)
            return false;

        // Where the player sees it on the screen, and how large
        var seen = Vector3.LerpUnclamped(eyes, middle, 1 / depth);
        var radius = sun.Radius / depth;
        return seen.x > Screen.xMin - radius && seen.x < Screen.xMax + radius
            && seen.y > Screen.yMin - radius && seen.y < Screen.yMax + radius;
    }
}
