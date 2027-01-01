using System;
using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// A little model of the moon Io, in a brass cup on the rail of the deck. In the hand of the player it gives way when they squeeze
/// it, just like the real one between Jupiter and the other moons, and it gets hotter every time. Pressing its empty cup puts it back.
/// </summary>
public class LittleMoonView : MonoBehaviour
{
    private const float FlightDuration = .5f;
    private const float FlightHeight = .1f;
    /// <summary>In the clip, before it knocks.</summary>
    private const float KnockDelay = .02f;
    private const float FollowSpeed = 24;
    private const float AppearDuration = .4f;

    // Every hand holds a ball in its own way. So what counts is how much harder it squeezes than just before
    private const float HarderIsSqueeze = .24f;
    private const float SofterIsRelease = .16f;
    private const float SqueezeSpeed = 16;
    /// <summary>When nobody squeezes, Jupiter does it. In seconds for one time.</summary>
    private const float KneadDuration = 1.1f;

    private const float SqueezeVibration = .5f;
    private const float SqueezeVibrationDuration = .12f;

    private static readonly int Axis = Shader.PropertyToID("_Axis");
    private static readonly int Squeeze = Shader.PropertyToID("_Squeeze");
    private static readonly int Warmth = Shader.PropertyToID("_Warmth");

    [SerializeField, Tooltip("What the player points at to take it")]
    private PropButton _button;

    [SerializeField, Tooltip("On the empty cup, to put it back. It needs a press, because the hand with the moon points everywhere")]
    private PropButton _holder;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField, Tooltip("What moves to the hand. Its origin is the middle of the ball")]
    private Transform _moon;

    [SerializeField]
    private Renderer _ball;

    [SerializeField, Tooltip("In metres")]
    private float _radius = .034f;

    [SerializeField]
    private AudioSource _knockSound;

    [SerializeField]
    private AudioSource _squeezeSound;

    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private HandGrip _grip;
    private MaterialPropertyBlock _look;
    private Vector3 _placeInHolder;
    private Quaternion _turnInHolder;
    private Vector3 _flightStart;
    private Quaternion _flightStartTurn;
    private float _flight = 1;
    private InteractorHandedness _hand;
    private Pose _palm;
    /// <summary>How flat it is now, from 0 to 1.</summary>
    private float _flat;
    /// <summary>The loosest since the last squeeze, or the hardest since this one started.</summary>
    private float _turningPoint;
    private bool _isSqueezed;
    private float _kneading = 1;

    /// <summary>The player squeezed it, or Jupiter did.</summary>
    public event Action OnSqueezed;

    /// <summary>The player has it in their hand.</summary>
    public bool IsTaken { get; private set; }
    /// <summary>From 0 to 1.</summary>
    public float Heat { get; set; }

    /// <summary>By Jupiter, and not by the player.</summary>
    public bool IsKneaded => _kneading < 1;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _grip = new HandGrip();
        _look = new MaterialPropertyBlock();
        _placeInHolder = _moon.localPosition;
        _turnInHolder = _moon.localRotation;

        _button.OnPointedAtChanged += PointAt;
        _holder.OnPressed += PutBack;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _landmarkModel.OnSetSail += PackUp;
        _landmarkModel.OnDocked += Appear;
        UpdateHolder();
        // The deck is already there while it still sails to this place, and the moon only belongs here
        if (_landmarkModel.IsSailing)
            transform.localScale = Vector3.zero;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _landmarkModel.OnSetSail -= PackUp;
        _landmarkModel.OnDocked -= Appear;
    }

    /// <summary>To the hand that pointed at it.</summary>
    public void Take()
    {
        if (IsTaken)
            return;

        _hand = _button.UsedBy;
        IsTaken = true;
        _isSqueezed = false;
        _turningPoint = 1;
        _palm = _moon.GetWorldPose();
        Fly();
    }

    public void PutBack()
    {
        if (!IsTaken)
            return;

        IsTaken = false;
        Fly();
    }

    /// <summary>Jupiter squeezes it, for a player who doesn't know how.</summary>
    public void Knead()
    {
        if (!IsKneaded)
            _kneading = 0;
    }

    /// <summary>It is back at once, for when nobody sees it.</summary>
    public void Restore()
    {
        IsTaken = false;
        _flight = 1;
        _kneading = 1;
        _flat = 0;
        Heat = 0;
        _moon.SetLocalPositionAndRotation(_placeInHolder, _turnInHolder);
        _glow.IsWaiting = false;
        UpdateHolder();
    }

    /// <summary>The player can take it, so it asks for attention.</summary>
    public void SetWaiting(bool isWaiting) => _glow.IsWaiting = isWaiting && !IsTaken;

    private void Appear() => transform.DOScale(1, AppearDuration).SetEase(Ease.OutBack).SetLink(gameObject);

    /// <summary>The deck sails away, and the moon stays here.</summary>
    private void PackUp(LandmarkView destination)
    {
        PutBack();
        _glow.IsWaiting = false;
        transform.DOScale(0, AppearDuration).SetDelay(FlightDuration).SetEase(Ease.InBack).SetLink(gameObject);
    }

    private void PointAt(bool isPointedAt) => _glow.IsPointedAt = isPointedAt;

    private void OnMenuChanged(MenuScreen screen) => UpdateHolder();

    private void UpdateHolder() => _holder.SetEnabled(IsTaken && !_menuModel.IsOpen);

    private void Fly()
    {
        _glow.IsWaiting = _glow.IsPointedAt = false;
        UpdateHolder();
        _flight = 0;
        _moon.GetPositionAndRotation(out _flightStart, out _flightStartTurn);
        // It knocks when it leaves its cup, and when it is back in it
        if (IsTaken)
            _knockSound.Play();
        else
            _knockSound.PlayDelayed(FlightDuration - KnockDelay);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        var isHeld = IsTaken && _grip.Read(_hand);
        if (isHeld)
            _palm = _grip.Palm;
        if (IsTaken || _flight < 1)
            Move();
        Give(isHeld && _flight >= 1 ? _grip.Strength : 0);
        Show();
    }

    private void Move()
    {
        var (place, turn) = IsTaken ? PoseInHand() : PoseInHolder();
        if (_flight < 1)
        {
            _flight = Mathf.Min(1, _flight + Time.deltaTime / FlightDuration);
            var passed = Mathf.SmoothStep(0, 1, _flight);
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(passed * Mathf.PI));
            _moon.SetPositionAndRotation(Vector3.Lerp(_flightStart, place, passed) + arc, Quaternion.Slerp(_flightStartTurn, turn, passed));
            return;
        }

        var step = Smoothing.Step(FollowSpeed);
        _moon.SetPositionAndRotation(Vector3.Lerp(_moon.position, place, step), Quaternion.Slerp(_moon.rotation, turn, step));
    }

    private (Vector3, Quaternion) PoseInHand() => (_palm.position + _palm.up * _radius, _palm.rotation);

    private (Vector3, Quaternion) PoseInHolder()
    {
        var holder = _moon.parent;
        return (holder.TransformPoint(_placeInHolder), holder.rotation * _turnInHolder);
    }

    /// <summary>It follows the fingers, and every new squeeze counts.</summary>
    private void Give(float strength)
    {
        if (IsKneaded)
        {
            var wasLoose = _kneading == 0;
            _kneading = Mathf.Min(1, _kneading + Time.deltaTime / KneadDuration);
            _flat = Mathf.Sin(_kneading * Mathf.PI);
            if (wasLoose)
                Report();
            return;
        }

        _flat = Mathf.Lerp(_flat, strength, Smoothing.Step(SqueezeSpeed));
        if (!IsTaken || _flight < 1)
            return;

        if (_isSqueezed)
        {
            _turningPoint = Mathf.Max(_turningPoint, strength);
            if (strength < _turningPoint - SofterIsRelease)
                (_isSqueezed, _turningPoint) = (false, strength);
            return;
        }

        _turningPoint = Mathf.Min(_turningPoint, strength);
        if (strength < _turningPoint + HarderIsSqueeze)
            return;

        (_isSqueezed, _turningPoint) = (true, strength);
        var pointer = _playerRig.PointerOf(_hand);
        if (pointer != null)
            pointer.Vibrate(SqueezeVibration, SqueezeVibrationDuration);
        Report();
    }

    private void Report()
    {
        _squeezeSound.Play();
        OnSqueezed?.Invoke();
    }

    private void Show()
    {
        // Between the fingers and the palm
        _look.SetVector(Axis, _ball.transform.InverseTransformDirection(_moon.up));
        _look.SetFloat(Squeeze, _flat);
        _look.SetFloat(Warmth, Heat);
        _ball.SetPropertyBlock(_look);
    }
}
