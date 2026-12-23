using UnityEngine;

/// <summary>Swaps space for the surface of the visited planet, and back.</summary>
public class PlanetManagerView : MonoBehaviour
{
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private PlanetSurfaceView _activeSurface;

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += UpdateSurface;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= UpdateSurface;
    }

    private void UpdateSurface(PlayerState state)
    {
        var onSurface = state == PlayerState.Surface;
        RenderSettings.skybox = onSurface ? _planetModel.CurrentPlanetInfo.Skybox : _planetModel.SpaceSkybox;
        RenderSettings.fog = onSurface;

        if (onSurface)
            _activeSurface = Instantiate(_planetModel.CurrentPlanetInfo.PlanetSurface, transform);
        else if (_activeSurface != null)
            Destroy(_activeSurface.gameObject);
    }
}
