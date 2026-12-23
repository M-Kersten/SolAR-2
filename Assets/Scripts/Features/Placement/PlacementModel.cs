using System;
using UnityEngine;

public class PlacementModel : MonoBehaviour
{
    public SolarPlacementView SolarSystem;

    [Tooltip("How far in front of the player the sun appears, in metres")]
    public float SpawnDistance;

    [Tooltip("How far below eye level the sun appears, in metres")]
    public float SpawnDrop = .25f;

    /// <summary>The player grabbed the sun for the first time since they started placing it.</summary>
    public event Action OnSolarSystemGrabbed;

    internal void GrabSolarSystem()
    {
        OnSolarSystemGrabbed?.Invoke();
    }
}
