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

    /// <summary>The player knows how to grab the sun.</summary>
    public bool HasBeenGrabbed { get; private set; }

    /// <summary>Where the sun appears.</summary>
    public Vector3 Spot { get; internal set; }

    /// <summary>What gives light in the player's room: the sun, or the light that is going to be the sun. Null at the kiosk.</summary>
    public Transform Light { get; internal set; }

    internal void StartPlacing() => HasBeenGrabbed = false;

    internal void GrabSolarSystem()
    {
        HasBeenGrabbed = true;
        OnSolarSystemGrabbed?.Invoke();
    }
}
