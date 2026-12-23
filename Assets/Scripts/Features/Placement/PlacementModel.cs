using System;
using UnityEngine;

public class PlacementModel : MonoBehaviour
{
    public SolarPlacementView SolarSystem;

    [Tooltip("How far in front of the player the sun appears, in metres")]
    public float SpawnDistance;
    [Tooltip("How far below eye level the sun appears, in metres")]
    public float SpawnDrop = .25f;

    public event Action OnSolarSystemPlaced;
    public event Action OnSolarSystemMoved;

    internal void MovedSolarSystem()
    {
        OnSolarSystemMoved?.Invoke();
    }

    internal void PlaceSolarSystem()
    {
        OnSolarSystemPlaced?.Invoke();
    }
}
