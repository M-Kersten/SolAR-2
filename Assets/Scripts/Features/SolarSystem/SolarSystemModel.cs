using System;
using UnityEngine;

public class SolarSystemModel : MonoBehaviour
{
    public event Action OnSolarSystemSpawned;

    internal void SpawnSolarSystem()
    {
        OnSolarSystemSpawned?.Invoke();
    }
}
