using UnityEngine;

public class SolarSystemController : MonoBehaviour
{
    public void SpawnPlanets()
    {
        App.Get<SolarSystemModel>().SpawnSolarSystem();
    }
}
