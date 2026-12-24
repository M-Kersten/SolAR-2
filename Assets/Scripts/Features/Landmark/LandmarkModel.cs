using System;
using UnityEngine;

/// <summary>The places on the planet that the player can travel to.</summary>
public class LandmarkModel : MonoBehaviour
{
    public event Action OnPointedAtChanged;
    public event Action OnInvitedChanged;
    /// <summary>Passes the point on the ground where the player comes to stand.</summary>
    public event Action<Vector3> OnTravelled;
    /// <summary>The player stands at the landmark, so things can be put around them.</summary>
    public event Action OnArrived;
    /// <summary>The player pointed at somebody who is right next to them.</summary>
    public event Action<LandmarkView> OnMet;
    /// <summary>The deck under the player leaves for another place. The player stays on it.</summary>
    public event Action<LandmarkView> OnSetSail;
    /// <summary>The deck comes out of the clouds at that place.</summary>
    public event Action OnDocked;

    /// <summary>Everything that the player can travel to on this planet, also the place where they are.</summary>
    public LandmarkView[] All { get; private set; } = Array.Empty<LandmarkView>();
    /// <summary>The landmark under the player's pointer. Null when there is none.</summary>
    public LandmarkView PointedAt { get; private set; }
    /// <summary>The landmark that the robot offers to go to. Null when it waits next to the player.</summary>
    public LandmarkView Invited { get; private set; }
    /// <summary>Where the player is.</summary>
    public LandmarkView Current { get; private set; }
    public bool IsSailing { get; private set; }
    /// <summary>The player is where they landed, or came back there.</summary>
    public bool IsAtBaseCamp => Current == null || Current.Info == _baseCamp;

    private LandmarkInfo _baseCamp;

    internal void StartAt(LandmarkView baseCamp, LandmarkView[] all)
    {
        All = all;
        Current = baseCamp;
        _baseCamp = baseCamp != null ? baseCamp.Info : null;
    }

    internal void PointAt(LandmarkView landmark)
    {
        if (PointedAt == landmark)
            return;

        PointedAt = landmark;
        OnPointedAtChanged?.Invoke();
    }

    internal void Invite(LandmarkView landmark)
    {
        if (Invited == landmark)
            return;

        Invited = landmark;
        OnInvitedChanged?.Invoke();
    }

    internal void Meet(LandmarkView landmark)
    {
        OnMet?.Invoke(landmark);
    }

    internal void Arrive(LandmarkView landmark)
    {
        PointAt(null);
        Invited = null;
        Current = landmark;
        OnTravelled?.Invoke(landmark.ArrivalSpot());
        OnArrived?.Invoke();
    }

    internal void SetSail(LandmarkView landmark)
    {
        PointAt(null);
        Invited = null;
        IsSailing = true;
        OnSetSail?.Invoke(landmark);
    }

    internal void ComeNear(LandmarkView sight, LandmarkView[] all)
    {
        All = all;
        Current = sight;
    }

    internal void Dock()
    {
        IsSailing = false;
        OnDocked?.Invoke();
    }

    internal void Forget()
    {
        IsSailing = false;
        PointAt(null);
        Invite(null);
        Current = null;
        All = Array.Empty<LandmarkView>();
    }
}
