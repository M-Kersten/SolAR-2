using UnityEngine;

public class PlanetSurfaceView : MonoBehaviour
{
    public Transform SpawnPosition;

    [SerializeField, Tooltip("Leave it empty when the player stands on something flat, like the lookout deck")]
    private Terrain _terrain;

    [SerializeField, Tooltip("The landmark at the place where the player lands, to come back to")]
    private LandmarkView _baseCamp;

    /// <summary>Also works on the prefab, before the player is on the planet.</summary>
    public LandmarkView[] Landmarks => GetComponentsInChildren<LandmarkView>(true);

    private void Start()
    {
        App.Get<LandmarkModel>().StartAt(_baseCamp, Landmarks);
        Land();
        App.Get<DialogController>().Talk(App.Get<PlanetModel>().CurrentPlanetInfo.PlanetWelcomeDialog);
    }

    /// <summary>Puts the player on the ground at their own height, whether they are sitting or standing.</summary>
    public void Land()
    {
        var ground = SpawnPosition.position;
        ground.y = GroundAt(ground);
        App.Get<PlanetModel>().SpawnOnPlanet(ground);
    }

    /// <summary>World height of the ground at a place.</summary>
    public float GroundAt(Vector3 place)
    {
        return _terrain == null ? SpawnPosition.position.y : _terrain.transform.position.y + _terrain.SampleHeight(place);
    }
}
