using System;
using System.Linq;
using UnityEngine;

public class PlanetModel : MonoBehaviour
{
    public Material SpaceSkybox;
    public PlanetInfo[] PlanetInfos;

    /// <summary>Passes the point on the ground where the player lands.</summary>
    public event Action<Vector3> OnSpawnedOnPlanet;

    /// <summary>The planet that the player visited last. Null until the first visit.</summary>
    public PlanetInfo CurrentPlanetInfo { get; private set; }

    internal void SpawnOnPlanet(Vector3 ground)
    {
        OnSpawnedOnPlanet?.Invoke(ground);
    }

    internal void UpdatePlanetInfo(PlanetName planetName)
    {
        CurrentPlanetInfo = PlanetInfos.Single(item => item.Name == planetName);
    }
}
