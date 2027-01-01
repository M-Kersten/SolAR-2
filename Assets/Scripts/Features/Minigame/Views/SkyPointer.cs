using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Where the player points in the sky, in a game where they follow something there. That is the hand that is closest to it.
/// Without a hand it is their head, so who only looks can play along too.
/// </summary>
public class SkyPointer
{
    /// <summary>In degrees from what there is to follow. A head that looks further away is about something else.</summary>
    private const float HeadReach = 17;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    private readonly PlayerRig _playerRig = App.Get<PlayerRig>();

    /// <summary>In the world. Null when the player points at something else, or at nothing.</summary>
    public Vector3? Direction { get; private set; }

    /// <summary>Where that starts: at the hand, or between the eyes.</summary>
    public Vector3 Origin { get; private set; }

    /// <summary>What points there. Null when that is the head.</summary>
    public NearFarInteractor Hand { get; private set; }

    /// <summary>For every frame.</summary>
    /// <param name="sight">The direction to what there is to follow</param>
    /// <param name="handReach">In degrees from there. A hand that points further away is about something else</param>
    public void Aim(Vector3 sight, float handReach) => Find(sight, true, handReach);

    /// <summary>The same, for something so close that it is in another direction for each hand.</summary>
    /// <param name="place">In the world</param>
    /// <param name="handReach">In degrees from there</param>
    public void AimAt(Vector3 place, float handReach) => Find(place, false, handReach);

    private void Find(Vector3 goal, bool isDirection, float handReach)
    {
        Direction = null;
        Hand = null;
        var nearest = handReach;
        foreach (var hand in Hands)
        {
            var pointer = _playerRig.PointerOf(hand);
            if (pointer == null)
                continue;

            var origin = pointer.BeamOrigin();
            var angle = Vector3.Angle(origin.forward, SightFrom(origin.position));
            if (angle > nearest)
                continue;

            nearest = angle;
            Direction = origin.forward;
            Origin = origin.position;
            Hand = pointer;
        }

        var eyes = _playerRig.Camera.transform;
        if (Hand != null || Vector3.Angle(eyes.forward, SightFrom(eyes.position)) > HeadReach)
            return;

        Direction = eyes.forward;
        Origin = eyes.position;

        Vector3 SightFrom(Vector3 place) => isDirection ? goal : goal - place;
    }
}
