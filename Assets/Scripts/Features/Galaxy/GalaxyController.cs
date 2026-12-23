using UnityEngine;

public class GalaxyController : MonoBehaviour
{
    private GalaxyModel _galaxyModel;
    private MenuController _menuController;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _galaxyModel = App.Get<GalaxyModel>();
        _menuController = App.Get<MenuController>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += ResetForIntro;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= ResetForIntro;
    }

    /// <summary>Flies the player to a star in the galaxy, which becomes the sun to put in their room.</summary>
    public void StartGame()
    {
        if (_galaxyModel.IsZooming)
            return;

        _menuController.Close();
        _galaxyModel.StartZoom();
    }

    public void ZoomedIn()
    {
        _galaxyModel.CompleteZoom();
        _playerStateController.MoveSolarSystem();
    }

    private void ResetForIntro(PlayerState state)
    {
        if (state == PlayerState.Intro)
            _galaxyModel.Reset();
    }
}
