using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public class PlanetModel : MonoBehaviour
{
    /// <summary>In seconds, from <see cref="OnLeaving"/> until everything turns black.</summary>
    public const float LeavingTime = 1.8f;
    /// <summary>In seconds after <see cref="OnLeaving"/>. The robot has rolled up the poster and lets go of it.</summary>
    public const float FlyAheadTime = .3f;

    [Tooltip("Around the player when they are not on a planet. That is their own room, so it only holds the light in it")]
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
    /// <summary>The robot has said what it wanted to say. Now it gets dark, and the robot flies ahead.</summary>
    public event Action OnLeaving;

    /// <summary>The planet that the player visited last. Null until the first visit.</summary>
    public PlanetInfo CurrentPlanetInfo { get; private set; }
    /// <summary>The planet under the player's pointer. Null when there is none.</summary>
    public PlanetView PointedAt { get; private set; }
    /// <summary>The planet whose poster the robot shows. Null when the robot is with the player.</summary>
    public PlanetView Visited { get; private set; }
    public bool IsDeparting { get; private set; }
    /// <summary>A painted place is large, so it can still be on its way to the memory. Null when nothing is.</summary>
    internal AsyncOperation Loading { get; set; }

    private readonly List<PlanetView> _planets = new();

    public PlanetInfo InfoOf(PlanetView planet) => PlanetInfos.Single(info => info.Name == planet.PlanetName);

    /// <summary>The planet as it floats around the player. Null until they have been in space.</summary>
    public PlanetView ViewOf(PlanetInfo planet) => _planets.SingleOrDefault(view => view.PlanetName == planet.Name);

    internal void Add(PlanetView planet) => _planets.Add(planet);

    internal void Remove(PlanetView planet) => _planets.Remove(planet);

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

    internal void Leave()
    {
        OnLeaving?.Invoke();
    }
}
