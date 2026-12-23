using UnityEngine;
using UnityEngine.UIElements;

[RequireComponent(typeof(WorldPanel))]
public class MainMenuView : MonoBehaviour
{
    private WorldPanel _panel;
    private MenuModel _menuModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _menuModel = App.Get<MenuModel>();

        _menuModel.OnScreenChanged += UpdateVisibility;
    }

    private void Start()
    {
        _panel.Find<Button>("explore").clicked += App.Get<GalaxyController>().StartGame;
        _panel.Find<Button>("settings").clicked += App.Get<MenuController>().OpenSettings;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= UpdateVisibility;
    }

    private void UpdateVisibility(MenuScreen screen)
    {
        _panel.SetVisible(screen == MenuScreen.Main);
    }
}
