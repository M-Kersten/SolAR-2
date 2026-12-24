using UnityEngine;

/// <summary>Decides which menu is open. The main menu is the kiosk of the intro, the pause menu belongs to everything after it.</summary>
public class MenuController : MonoBehaviour
{
    private FaderModel _faderModel;
    private MenuModel _menuModel;
    private PlayerStateModel _playerStateModel;

    public bool CanPause => _playerStateModel.CurrentPlayerState is PlayerState.Placing or PlayerState.Space or PlayerState.Surface
        && !_faderModel.IsFading;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _menuModel = App.Get<MenuModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += OpenForState;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OpenForState;
    }

    private void OpenForState(PlayerState state)
    {
        _menuModel.Open(state == PlayerState.Intro ? MenuScreen.Main : MenuScreen.None);
    }

    public void TogglePause()
    {
        if (_menuModel.IsOpen && _playerStateModel.CurrentPlayerState != PlayerState.Intro)
            Close();
        else
            OpenPause();
    }

    public void OpenPause()
    {
        if (CanPause)
            _menuModel.Open(MenuScreen.Pause);
    }

    public void OpenSettings()
    {
        _menuModel.Open(MenuScreen.Settings);
    }

    public void ToggleSettings()
    {
        if (_menuModel.CurrentScreen == MenuScreen.Settings)
            CloseSettings();
        else
            OpenSettings();
    }

    /// <summary>Goes back to where the player came from.</summary>
    public void CloseSettings()
    {
        _menuModel.Open(_playerStateModel.CurrentPlayerState == PlayerState.Intro ? MenuScreen.Main : MenuScreen.Pause);
    }

    public void Close()
    {
        _menuModel.Open(MenuScreen.None);
    }
}
