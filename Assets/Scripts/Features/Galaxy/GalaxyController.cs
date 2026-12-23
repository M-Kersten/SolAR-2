using UnityEngine;

public class GalaxyController : MonoBehaviour
{
    private GalaxyModel _galaxyModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _galaxyModel = App.Get<GalaxyModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
    }

    public void ZoomedIn()
    {
        _galaxyModel.FinishZoomingIn();
    }

    public void ZoomedOut()
    {
        _galaxyModel.FinishZoomingOut();
    }

    public void StartGame(Transform location)
    {
        _galaxyModel.UnCoupleStar();
        _galaxyModel.OnZoomInComplete += SwitchGameMode;
        ZoomInGalaxy(location, GalaxyButtonType.Play);
    }

    private void SwitchGameMode()
    {
        _galaxyModel.OnZoomInComplete -= SwitchGameMode;
        _galaxyModel.StartGame();
        _playerStateModel.UpdateState(PlayerState.Placing);
    }

    public void ZoomInGalaxy(Transform zoomLocation, GalaxyButtonType type)
    {
        _galaxyModel.SelectedGalaxyButtonType = type;
        _galaxyModel.StartZooming(zoomLocation.position);
    }

    public void ZoomOutGalaxy(Transform zoomLocation)
    {
        _galaxyModel.StartZoomingOut(zoomLocation.position);
    }
}
