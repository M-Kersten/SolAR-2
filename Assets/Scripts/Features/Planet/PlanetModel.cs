using System;
using System.Linq;
using UnityEngine;

public class PlanetModel : MonoBehaviour
{
    public Material SpaceSkybox;
    public PlanetInfo[] PlanetInfos;

    /// <summary>Passes the point on the ground where the player lands.</summary>
    public event Action<Vector3> OnSpawnedOnPlanet;
    /// <summary>The player stands on the planet, so things can be put in front of them.</summary>
    public event Action OnLanded;
    public event Action OnPointedAtChanged;
    public event Action OnVisitChanged;
    /// <summary>Passes the poster of the visited planet when it has its place.</summary>
    public event Action<Transform> OnPosterHung;
    /// <summary>The player has a ticket and leaves for the visited planet in a moment.</summary>
    public event Action OnDeparting;

    /// <summary>The planet that the player visited last. Null until the first visit.</summary>
    public PlanetInfo CurrentPlanetInfo { get; private set; }
    /// <summary>The planet under the player's pointer. Null when there is none.</summary>
    public PlanetView PointedAt { get; private set; }
    /// <summary>The planet whose poster the robot shows. Null when the robot is with the player.</summary>
    public PlanetView Visited { get; private set; }
    public bool IsDeparting { get; private set; }

    public PlanetInfo InfoOf(PlanetView planet) => PlanetInfos.Single(info => info.Name == planet.PlanetName);

    internal void SpawnOnPlanet(Vector3 ground)
    {
        OnSpawnedOnPlanet?.Invoke(ground);
        OnLanded?.Invoke();
    }

    internal void PointAt(PlanetView planet)
    {
        PointedAt = planet;
        OnPointedAtChanged?.Invoke();
    }

    internal void Visit(PlanetView planet)
    {
        Visited = planet;
        IsDeparting = false;
        if (planet != null)
            CurrentPlanetInfo = InfoOf(planet);

        OnVisitChanged?.Invoke();
    }

    internal void HangPoster(Transform poster)
    {
        OnPosterHung?.Invoke(poster);
    }

    internal void Depart()
    {
        IsDeparting = true;
        OnDeparting?.Invoke();
    }
}
