using System.Collections;
using UnityEngine;

/// <summary>Swaps space for the surface of the visited planet, and back.</summary>
public class PlanetManagerView : MonoBehaviour
{
    private const string PaintedPlaces = "Places/";

    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private PlanetSurfaceView _activeSurface;

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnDeparting += LoadAhead;
        _playerStateModel.OnStateChanged += UpdateSurface;
    }

    private void OnDestroy()
    {
        _planetModel.OnDeparting -= LoadAhead;
        _playerStateModel.OnStateChanged -= UpdateSurface;
    }

    /// <summary>The ticket and the departure take more than two seconds. Loading in that time keeps the picture steady.</summary>
    private void LoadAhead()
    {
        if (_planetModel.CurrentPlanetInfo.HasPaintedPlace)
            _planetModel.Loading = Resources.LoadAsync<PlanetSurfaceView>(PaintedPlaces + _planetModel.CurrentPlanetInfo.PaintedPlace);
    }

    private void UpdateSurface(PlayerState state)
    {
        var onSurface = state == PlayerState.Surface;
        RenderSettings.skybox = onSurface ? _planetModel.CurrentPlanetInfo.Skybox : _planetModel.SpaceSkybox;
        RenderSettings.fog = onSurface && _planetModel.CurrentPlanetInfo.HasFog;

        if (onSurface)
            _activeSurface = Instantiate(SurfaceOf(_planetModel.CurrentPlanetInfo), transform);
        else if (_activeSurface != null)
            StartCoroutine(RemoveSurface());

        _planetModel.Loading = null;
    }

    private static PlanetSurfaceView SurfaceOf(PlanetInfo planet)
    {
        return planet.HasPaintedPlace ? Resources.Load<PlanetSurfaceView>(PaintedPlaces + planet.PaintedPlace) : planet.PlanetSurface;
    }

    private IEnumerator RemoveSurface()
    {
        Destroy(_activeSurface.gameObject);
        _activeSurface = null;
        // Unity destroys it at the end of the frame. Until then its pictures are still in use
        yield return null;
        Resources.UnloadUnusedAssets();
    }
}
