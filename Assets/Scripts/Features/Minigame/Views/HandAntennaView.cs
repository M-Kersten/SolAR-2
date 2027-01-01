using System;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// An antenna on a grip. It waits in its stand until the player points at it and presses. Then it flies into that hand and
/// points where the hand points. Pressing the empty stand puts it back.
/// </summary>
public class HandAntennaView : MonoBehaviour
{
    private const float FlightDuration = .4f;
    private const float FlightHeight = .07f;
    /// <summary>In the clip, before the wood knocks.</summary>
    private const float KnockDelay = .02f;
    /// <summary>In degrees per second, when it lands in its stand.</summary>
    private const float LandingKnock = 120;
    /// <summary>The middle of the wire swings no further than this. In metres</summary>
    private const float MostWireSwing = .15f;
    // The beam comes out of the front of the controller. The grip is a bit lower
    private static readonly Vector3 PlaceInHand = new(0, -.035f, .02f);
    private const float FollowSpeed = 28;
    private const float StrongestBuzz = .55f;
    private const float WeakestBuzz = .05f;
    private const float BuzzDuration = .12f;

    [SerializeField, Tooltip("On the stand, so it is also there when the antenna is not")]
    private PropButton _stand;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField, Tooltip("What moves to the hand. It points to +Z")]
    private Transform _antenna;

    [SerializeField, Tooltip("From the radio to the grip")]
    private LineRenderer _wire;

    [SerializeField, Tooltip("Where the wire comes out of the radio")]
    private Transform _wireStart;

    [SerializeField, Tooltip("Where the wire goes into the grip")]
    private Transform _wireEnd;

    [SerializeField, Tooltip("What it stands on. The wire lies on top of it")]
    private Renderer _table;

    [SerializeField]
    private AudioSource _audioSource;

    private PlayerRig _playerRig;
    private Vector3 _placeInStand;
    private Quaternion _turnInStand;
    private Vector3 _flightStart;
    private Quaternion _flightStartTurn;
    private float _flight = 1;
    private InteractorHandedness _hand;
    private readonly Spring _landing = new(20, .3f);
    private readonly Spring _wireMiddle = new(9, .25f);
    private bool _hangs;

    public event Action OnTaken;
    public event Action OnPutBack;

    public bool IsTaken { get; private set; }
    /// <summary>In the world.</summary>
    public Vector3 Direction => _antenna.forward;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _placeInStand = _antenna.localPosition;
        _turnInStand = _antenna.localRotation;
        _stand.OnPointedAtChanged += PointAt;
        _stand.OnPressed += Press;
        _glow.IsWaiting = true;
    }

    public void SetEnabled(bool isEnabled) => _stand.SetEnabled(isEnabled);

    /// <summary>For players who can't hear well: the controller buzzes with the beeps.</summary>
    public void Buzz(float strength)
    {
        var pointer = IsTaken ? _playerRig.PointerOf(_hand) : null;
        if (pointer != null)
            pointer.Vibrate(Mathf.Lerp(WeakestBuzz, StrongestBuzz, strength), BuzzDuration);
    }

    public void PutBack()
    {
        if (!IsTaken)
            return;

        IsTaken = false;
        Fly();
        OnPutBack?.Invoke();
    }

    private void PointAt(bool isPointedAt) => _glow.IsPointedAt = isPointedAt;

    private void Press()
    {
        if (IsTaken)
        {
            PutBack();
            return;
        }

        _hand = _stand.PressedBy;
        IsTaken = true;
        Fly();
        OnTaken?.Invoke();
    }

    private void Fly()
    {
        _glow.IsWaiting = !IsTaken;
        // The hand with the antenna points everywhere, also at the empty stand
        _stand.NeedsPress = IsTaken;
        _flight = 0;
        _antenna.GetPositionAndRotation(out _flightStart, out _flightStartTurn);
        // It knocks when it leaves the stand, and when it is back in it
        if (IsTaken)
            _audioSource.Play();
        else
            _audioSource.PlayDelayed(FlightDuration - KnockDelay);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        if (_flight < 1)
        {
            var (place, turn) = IsTaken ? PoseInHand() : PoseInStand();
            _flight = Mathf.Min(1, _flight + Time.deltaTime / FlightDuration);
            var passed = Mathf.SmoothStep(0, 1, _flight);
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(passed * Mathf.PI));
            _antenna.SetPositionAndRotation(Vector3.Lerp(_flightStart, place, passed) + arc, Quaternion.Slerp(_flightStartTurn, turn, passed));
            if (_flight >= 1 && !IsTaken)
                _landing.Push(Vector3.right * LandingKnock);
        }
        else if (IsTaken)
        {
            // A hand is never quite still, and at the end of an antenna that shows
            var (place, turn) = PoseInHand();
            var step = Smoothing.Step(FollowSpeed);
            _antenna.SetPositionAndRotation(Vector3.Lerp(_antenna.position, place, step), Quaternion.Slerp(_antenna.rotation, turn, step));
        }
        else
        {
            var swing = Quaternion.Euler(_landing.Move(Vector3.zero, Time.deltaTime));
            _antenna.SetLocalPositionAndRotation(_placeInStand, _turnInStand * swing);
        }

        HangWire();
    }

    /// <summary>When the headset loses the hand for a moment, the antenna stays where it is.</summary>
    private (Vector3, Quaternion) PoseInHand()
    {
        var pointer = _playerRig.PointerOf(_hand);
        if (pointer == null)
            return (_antenna.position, _antenna.rotation);

        var origin = pointer.BeamOrigin();
        return (origin.position + origin.rotation * PlaceInHand, origin.rotation);
    }

    private (Vector3, Quaternion) PoseInStand()
    {
        var stand = _antenna.parent;
        return (stand.TransformPoint(_placeInStand), stand.rotation * _turnInStand);
    }

    /// <summary>Hangs down more when both ends are close together.</summary>
    private void HangWire()
    {
        const float Length = 1.1f;
        const float MostSlack = .42f;
        var (start, end) = (_wireStart.position, _wireEnd.position);
        var slack = Mathf.Clamp((Length - Vector3.Distance(start, end)) * .5f, .02f, MostSlack);
        // It has some weight, so its middle comes a bit later than its ends
        var middle = (start + end) / 2 + Vector3.down * slack;
        if (!_hangs)
            _wireMiddle.Jump(middle);
        _hangs = true;
        var swing = Vector3.ClampMagnitude(_wireMiddle.Move(middle, Time.deltaTime) - middle, MostWireSwing);
        var last = _wire.positionCount - 1;
        for (var i = 0; i <= last; i++)
        {
            var part = i / (float)last;
            _wire.SetPosition(i, OnTable(Vector3.Lerp(start, end, part) + (Vector3.down * slack + swing) * (4 * part * (1 - part))));
        }
    }

    private Vector3 OnTable(Vector3 place)
    {
        const float HalfWire = .003f;
        var top = _table.localBounds;
        var local = _table.transform.InverseTransformPoint(place);
        if (Mathf.Abs(local.x - top.center.x) > top.extents.x || Mathf.Abs(local.z - top.center.z) > top.extents.z)
            return place;

        local.y = Mathf.Max(local.y, top.max.y + HalfWire);
        return _table.transform.TransformPoint(local);
    }
}
