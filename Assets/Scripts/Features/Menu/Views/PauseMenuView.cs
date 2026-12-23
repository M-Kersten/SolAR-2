using UnityEngine;
using UnityEngine.UIElements;

[RequireComponent(typeof(WorldPanel))]
public class PauseMenuView : MonoBehaviour
{
    private WorldPanel _panel;
    private MenuModel _menuModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _menuModel = App.Get<MenuModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _menuModel.OnScreenChanged += UpdateVisibility;
    }

    private void Start()
    {
        var playerState = App.Get<PlayerStateController>();
        var menu = App.Get<MenuController>();

        _panel.Find<Button>("resume").clicked += menu.Close;
        _panel.Find<Button>("back-to-space").clicked += playerState.BackToSpace;
        _panel.Find<Button>("move-sun").clicked += playerState.MoveSolarSystem;
        _panel.Find<Button>("settings").clicked += menu.OpenSettings;
        _panel.Find<Button>("main-menu").clicked += playerState.BackToMainMenu;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= UpdateVisibility;
    }

    private void UpdateVisibility(MenuScreen screen)
    {
        if (screen == MenuScreen.Pause)
        {
            ShowOnlyIn(PlayerState.Surface, "back-to-space");
            ShowOnlyIn(PlayerState.Space, "move-sun");
        }

        _panel.SetVisible(screen == MenuScreen.Pause);
    }

    private void ShowOnlyIn(PlayerState state, string button)
    {
        _panel.Find<Button>(button).style.display =
            _playerStateModel.CurrentPlayerState == state ? DisplayStyle.Flex : DisplayStyle.None;
    }
}
