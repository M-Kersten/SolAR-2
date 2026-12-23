using UnityEngine;

public class SolarSystemView : MonoBehaviour
{
    // The part of a poster that an orbit must not cross, in metres from the middle of its rod
    private static readonly Rect Poster = Rect.MinMaxRect(-.33f, -.75f, .33f, .05f);
    private static readonly int ModelSun = Shader.PropertyToID("_ModelSun");

    public GameObject Planets;
    public GameObject Sun;

    private LineRenderer[] _orbits;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _orbits = Planets.GetComponentsInChildren<LineRenderer>(true);
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += UpdateVisibility;
        _planetModel.OnVisitChanged += ShowAllOrbits;
        _planetModel.OnPosterHung += HideOrbitsInFrontOf;
        Planets.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= UpdateVisibility;
        _planetModel.OnVisitChanged -= ShowAllOrbits;
        _planetModel.OnPosterHung -= HideOrbitsInFrontOf;
    }

    private void UpdateVisibility(PlayerState state)
    {
        Planets.SetActive(state == PlayerState.Space);
        Sun.SetActive(state is PlayerState.Placing or PlayerState.Space);

        // The props in space are lit by the sun as well, which has no light of its own
        var sun = Sun.transform.position;
        Shader.SetGlobalVector(ModelSun, new Vector4(sun.x, sun.y, sun.z, state == PlayerState.Space ? 1 : 0));
    }

    private void ShowAllOrbits()
    {
        foreach (var orbit in _orbits)
            orbit.enabled = true;
    }

    private void HideOrbitsInFrontOf(Transform poster)
    {
        foreach (var orbit in _orbits)
            orbit.enabled = !Crosses(orbit, poster);
    }

    private bool Crosses(LineRenderer orbit, Transform poster)
    {
        var eyes = poster.InverseTransformPoint(_playerRig.Camera.transform.position);
        for (var i = 0; i < orbit.positionCount; i++)
        {
            var point = poster.InverseTransformPoint(orbit.transform.TransformPoint(orbit.GetPosition(i)));
            // The player is on the side of -Z
            var depth = Mathf.InverseLerp(eyes.z, 0, point.z);
            if (depth is <= 0 or >= 1)
                continue;

            var onPoster = Vector3.LerpUnclamped(eyes, point, 1 / depth);
            if (Poster.Contains(onPoster))
                return true;
        }

        return false;
    }
}
