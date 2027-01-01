using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Something loose that flies to a hand of the player, comes along with it, and flies back to where it belongs. Whoever has it says in every
/// frame where it has to be.
/// </summary>
public class HandyThing
{
    private const float FlightDuration = .5f;
    private const float FlightHeight = .1f;
    private const float FollowSpeed = 24;

    private readonly Transform _thing;
    private readonly Vector3 _restingPlace;
    private readonly Quaternion _restingTurn;
    private Vector3 _flightStart;
    private Quaternion _flightStartTurn;
    private float _flight = 1;

    public HandyThing(Transform thing)
    {
        _thing = thing;
        _restingPlace = thing.localPosition;
        _restingTurn = thing.localRotation;
    }

    /// <summary>It has caught up with the hand, or it is back.</summary>
    public bool IsThere => _flight >= 1;

    /// <summary>It goes to somebody or somewhere else, in a small curve from where it is now.</summary>
    public void Leave()
    {
        _flight = 0;
        _thing.GetPositionAndRotation(out _flightStart, out _flightStartTurn);
    }

    /// <summary>At once, for when nobody sees it.</summary>
    public void Rest()
    {
        _flight = 1;
        _thing.SetLocalPositionAndRotation(_restingPlace, _restingTurn);
    }

    /// <summary>Back to where it belongs.</summary>
    public void GoHome() => Follow(new Pose(_thing.parent.TransformPoint(_restingPlace), _thing.parent.rotation * _restingTurn));

    public void Follow(Pose goal)
    {
        if (_flight < 1)
        {
            _flight = Mathf.Min(1, _flight + Time.deltaTime / FlightDuration);
            var passed = Mathf.SmoothStep(0, 1, _flight);
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(passed * Mathf.PI));
            _thing.SetPositionAndRotation(
                Vector3.Lerp(_flightStart, goal.position, passed) + arc,
                Quaternion.Slerp(_flightStartTurn, goal.rotation, passed));
            return;
        }

        // A hand is never quite still
        var step = Smoothing.Step(FollowSpeed);
        _thing.SetPositionAndRotation(Vector3.Lerp(_thing.position, goal.position, step), Quaternion.Slerp(_thing.rotation, goal.rotation, step));
    }

    /// <summary>In a hand. When the headset loses that for a moment, the thing stays where it is.</summary>
    /// <param name="place">From where the beam comes out of the hand, in metres</param>
    public Pose InHand(NearFarInteractor pointer, Vector3 place)
    {
        if (pointer == null)
            return new Pose(_thing.position, _thing.rotation);

        var origin = pointer.BeamOrigin();
        return new Pose(origin.position + origin.rotation * place, origin.rotation);
    }
}
