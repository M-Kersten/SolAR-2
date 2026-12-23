using UnityEngine;

public class PlanetSurfaceView : MonoBehaviour
{
    public Transform SpawnPosition;

    [SerializeField]
    private Terrain _terrain;

    [SerializeField, Tooltip("The landmark at the place where the player lands, to come back to")]
    private LandmarkView _baseCamp;

    /// <summary>Also works on the prefab, before the player is on the planet.</summary>
    public LandmarkView[] Landmarks => GetComponentsInChildren<LandmarkView>(true);

    private void Start()
    {
        var planetModel = App.Get<PlanetModel>();
        App.Get<LandmarkModel>().StartAt(_baseCamp, Landmarks);

        // Stand on the terrain at the player's own height, whether they are sitting or standing.
        var ground = SpawnPosition.position;
        ground.y = GroundAt(ground);
        planetModel.SpawnOnPlanet(ground);

        App.Get<DialogController>().Talk(planetModel.CurrentPlanetInfo.PlanetWelcomeDialog);
    }

    /// <summary>World height of the ground at a place.</summary>
    public float GroundAt(Vector3 place) => _terrain.transform.position.y + _terrain.SampleHeight(place);
}
