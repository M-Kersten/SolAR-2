using UnityEngine;

public class PlanetSurfaceView : MonoBehaviour
{
    public Transform SpawnPosition;

    [SerializeField]
    private Terrain _terrain;

    private void Start()
    {
        var planetModel = App.Get<PlanetModel>();

        // Stand on the terrain at the player's own height, whether they are sitting or standing.
        var ground = SpawnPosition.position;
        ground.y = _terrain.transform.position.y + _terrain.SampleHeight(ground);
        planetModel.SpawnOnPlanet(ground);

        App.Get<BotController>().WaitOnSurface();
        App.Get<DialogController>().Talk(planetModel.CurrentPlanetInfo.PlanetWelcomeDialog);
    }
}
