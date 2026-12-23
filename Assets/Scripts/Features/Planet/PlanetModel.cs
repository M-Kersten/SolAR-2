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

    /// <summary>The planet that the player visited last. Null until the first visit.</summary>
    public PlanetInfo CurrentPlanetInfo { get; private set; }
    /// <summary>The planet under the player's pointer. Null when there is none.</summary>
    public PlanetView PointedAt { get; private set; }
    /// <summary>The planet the robot flew to. Null when the robot is with the player.</summary>
    public PlanetView Visited { get; private set; }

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
        if (planet != null)
            CurrentPlanetInfo = PlanetInfos.Single(item => item.Name == planet.PlanetName);

        OnVisitChanged?.Invoke();
    }
}
