using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>The places on the planet that the player can travel to.</summary>
public class LandmarkModel : MonoBehaviour
{
    /// <summary>Time for the clouds to close around the deck when it leaves, and to open when it is there.</summary>
    public const float CloudsClosingTime = 3;
    public const float CloudsOpeningTime = 3.4f;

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
    /// <summary>
    /// The clouds close around the deck, and open again. Also when it only sails to another side of the place where it is.
    /// </summary>
    public event Action OnCloudsClosing;
    public event Action OnCloudsOpening;

    /// <summary>Everything that the player can travel to on this planet now, also the place where they are.</summary>
    public LandmarkView[] All => _places.Where(IsOpen).ToArray();
    /// <summary>The landmark under the player's pointer. Null when there is none.</summary>
    public LandmarkView PointedAt { get; private set; }
    /// <summary>The landmark that the robot offers to go to. Null when it waits next to the player.</summary>
    public LandmarkView Invited { get; private set; }
    /// <summary>Where the player is.</summary>
    public LandmarkView Current { get; private set; }
    public bool IsSailing { get; private set; }
    /// <summary>On this way there is something to see in the clouds, so the deck hardly moves.</summary>
    public bool IsDrifting { get; private set; }
    /// <summary>From 0 to 1: how far the rail around the player is in the floor of the deck, because they leave it for a while.</summary>
    public float OpenDeck { get; private set; }
    /// <summary>The player has not been here before, since they landed.</summary>
    public bool IsFirstVisit { get; private set; }
    /// <summary>The player is where they landed, or came back there.</summary>
    public bool IsAtBaseCamp => Current == null || Current.Info == _baseCamp;

    private readonly HashSet<LandmarkInfo> _visited = new();
    private LandmarkView[] _places = Array.Empty<LandmarkView>();
    private LandmarkInfo _baseCamp;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;

    private void Awake()
    {
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
    }

    /// <summary>
    /// The places on the side open when who lives on this planet has answered the question of the story. Before that they
    /// would lead the player away from it.
    /// </summary>
    public bool IsOpen(LandmarkView place)
    {
        return !place.Info.IsDetour || _passportModel.HasAnswer(_planetModel.CurrentPlanetInfo.Name);
    }

    /// <summary>The player was at this place, or met who is there, since they landed.</summary>
    public bool HasVisited(LandmarkInfo place) => _visited.Contains(place);

    internal void StartAt(LandmarkView baseCamp, LandmarkView[] all)
    {
        ComeNear(baseCamp, all);
        _baseCamp = baseCamp != null ? baseCamp.Info : null;
        RememberVisit();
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
        _visited.Add(landmark.Info);
        OnMet?.Invoke(landmark);
    }

    internal void Arrive(LandmarkView landmark)
    {
        PointAt(null);
        Invited = null;
        Current = landmark;
        RememberVisit();
        OnTravelled?.Invoke(landmark.ArrivalSpot());
        OnArrived?.Invoke();
    }

    internal void SetSail(LandmarkView landmark)
    {
        PointAt(null);
        Invited = null;
        IsSailing = true;
        IsDrifting = false;
        OnSetSail?.Invoke(landmark);
        CloseClouds();
    }

    /// <summary>Until it sets sail again.</summary>
    internal void Drift() => IsDrifting = true;

    internal void Open(float amount) => OpenDeck = amount;

    internal void CloseClouds() => OnCloudsClosing?.Invoke();

    internal void OpenClouds() => OnCloudsOpening?.Invoke();

    internal void ComeNear(LandmarkView sight, LandmarkView[] all)
    {
        _places = all;
        Current = sight;
    }

    internal void Dock()
    {
        IsSailing = false;
        RememberVisit();
        OnDocked?.Invoke();
        OpenClouds();
    }

    internal void Forget()
    {
        IsSailing = false;
        OpenDeck = 0;
        PointAt(null);
        Invite(null);
        Current = null;
        _places = Array.Empty<LandmarkView>();
        _visited.Clear();
    }

    /// <summary>Some places have no name, because the player never comes back there.</summary>
    private void RememberVisit() => IsFirstVisit = Current != null && _visited.Add(Current.Info);
}
