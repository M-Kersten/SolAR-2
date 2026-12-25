using System.Linq;
using UnityEngine;

/// <summary>
/// A painted landscape with more than one place to stand. A painting only looks right from one point, so every place has its
/// own. The player travels in the dark, and meanwhile the next painting takes the place of this one. All of them stay in
/// memory as long as the player is on the planet, so what they did somewhere is still there when they come back.
/// </summary>
[RequireComponent(typeof(PaintedPlaceView))]
public class PaintedWalkView : MonoBehaviour
{
    [SerializeField, Tooltip("The first one is where the player lands")]
    private PaintedSpot[] _spots;

    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private PaintedPlaceView _place;
    private PlanetModel _planetModel;
    private PaintedSpot _here;

    private void Awake()
    {
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _planetModel = App.Get<PlanetModel>();
        _place = GetComponent<PaintedPlaceView>();
        _here = _spots[0];

        // Before the signs look for a place, because they stay out of the way of what the player can point at
        _planetModel.OnSpawnedOnPlanet += Land;
        _landmarkModel.OnTravelled += Travel;
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= Land;
        _landmarkModel.OnTravelled -= Travel;
    }

    /// <summary>Also after a recenter, and then the player stays where they are.</summary>
    private void Land(Vector3 ground) => Show();

    private void Travel(Vector3 ground)
    {
        _here = _spots.Single(spot => spot.Landmark != null && spot.Landmark.Info == _landmarkModel.Current.Info);
        Show();
    }

    private void Show()
    {
        foreach (var spot in _spots)
            spot.gameObject.SetActive(spot == _here);
        _landmarkController.ComeNear(_here.Landmark, _here.Landmarks);
        _place.Show(_here);
    }
}
