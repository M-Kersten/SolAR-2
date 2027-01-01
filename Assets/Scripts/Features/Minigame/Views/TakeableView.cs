using System;
using UnityEngine;
using UnityEngine.Serialization;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Something that lies ready until the player takes it. Then it flies to that hand and stays there, upright, until the game
/// puts it back.
/// </summary>
public abstract class TakeableView : MonoBehaviour
{
    private const float FlightDuration = .5f;
    private const float FlightHeight = .08f;
    /// <summary>In the clip, before it knocks.</summary>
    private const float KnockDelay = .02f;
    private const float FollowSpeed = 22;

    [SerializeField, Tooltip("Where it lies, so it is also there when the thing itself is not")]
    private PropButton _button;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField, FormerlySerializedAs("_mug"), Tooltip("What moves to the hand")]
    private Transform _thing;

    [SerializeField]
    private AudioSource _takeSound;

    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private Vector3 _restingPlace;
    private Quaternion _restingTurn;
    private Vector3 _flightStart;
    private Quaternion _flightStartTurn;
    private float _flight = 1;
    private bool _isOffered;
    private bool _isTaken;
    private InteractorHandedness _hand;
    /// <summary>It hangs in the hand by its handle. The length and the damping make it swing once in .7 seconds, and settle in one.</summary>
    private readonly Swing _swing = new(.12f, 6);
    private Quaternion _upright = Quaternion.identity;

    /// <summary>The player has it in their hand.</summary>
    public event Action OnTaken;

    /// <summary>From the front of the controller, where the beam comes out.</summary>
    protected abstract Vector3 PlaceInHand { get; }

    protected Transform Thing => _thing;

    protected virtual void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _restingPlace = _thing.localPosition;
        _restingTurn = _thing.localRotation;
        _button.OnPointedAtChanged += isPointedAt => _glow.IsPointedAt = isPointedAt;
        _button.OnPressed += Take;
        _menuModel.OnScreenChanged += OnMenuChanged;
    }

    protected virtual void OnDestroy() => _menuModel.OnScreenChanged -= OnMenuChanged;

    /// <summary>What happens to it in the hand of the player.</summary>
    protected abstract void Use();

    /// <summary>It is back where it was, and the player can take it.</summary>
    protected void LieReady()
    {
        _isTaken = false;
        _flight = 1;
        _thing.SetLocalPositionAndRotation(_restingPlace, _restingTurn);
        Offer(true);
    }

    public void PutBack()
    {
        if (!_isTaken)
            return;

        _isTaken = false;
        Fly();
    }

    protected void Offer(bool isOffered)
    {
        _isOffered = isOffered;
        _glow.IsWaiting = isOffered;
        UpdateButton();
    }

    private void OnMenuChanged(MenuScreen screen) => UpdateButton();

    private void UpdateButton() => _button.SetEnabled(_isOffered && !_menuModel.IsOpen);

    private void Take()
    {
        _hand = _button.PressedBy;
        _isTaken = true;
        _swing.Rest();
        Offer(false);
        Fly();
        Use();
        OnTaken?.Invoke();
    }

    private void Fly()
    {
        _flight = 0;
        _thing.GetPositionAndRotation(out _flightStart, out _flightStartTurn);
        // It knocks when it leaves its place, and when it is back there
        if (_isTaken)
            _takeSound.Play();
        else
            _takeSound.PlayDelayed(FlightDuration - KnockDelay);
    }

    /// <summary>After the hands have moved.</summary>
    protected virtual void LateUpdate()
    {
        if (!_isTaken && _flight >= 1)
            return;

        var (place, turn) = _isTaken ? PoseInHand() : RestingPose();
        if (_flight < 1)
        {
            _flight = Mathf.Min(1, _flight + Time.deltaTime / FlightDuration);
            var passed = Mathf.SmoothStep(0, 1, _flight);
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(passed * Mathf.PI));
            _thing.SetPositionAndRotation(Vector3.Lerp(_flightStart, place, passed) + arc, Quaternion.Slerp(_flightStartTurn, turn, passed));
            return;
        }

        var step = Smoothing.Step(FollowSpeed);
        _thing.SetPositionAndRotation(Vector3.Lerp(_thing.position, place, step), Quaternion.Slerp(_thing.rotation, turn, step));
    }

    /// <summary>It hangs down whatever the hand does, so nobody spills. When the headset loses the hand for a moment, it stays where it is.</summary>
    private (Vector3, Quaternion) PoseInHand()
    {
        var pointer = _playerRig.PointerOf(_hand);
        if (pointer == null)
            return (_thing.position, _thing.rotation);

        var origin = pointer.BeamOrigin();
        var ahead = Vector3.ProjectOnPlane(origin.forward, Vector3.up);
        // Never from how it hangs now: then every swing would come on top of the last one
        _upright = ahead.sqrMagnitude > .01f ? Quaternion.LookRotation(ahead) : _upright;
        var turn = _upright * _swing.Move(origin.position, _upright, Time.deltaTime);
        return (origin.position + turn * PlaceInHand, turn);
    }

    private (Vector3, Quaternion) RestingPose()
    {
        var parent = _thing.parent;
        return (parent.TransformPoint(_restingPlace), parent.rotation * _restingTurn);
    }
}
