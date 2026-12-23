using UnityEngine;
using UnityEngine.UIElements;

[RequireComponent(typeof(WorldPanel))]
public class SettingsView : MonoBehaviour
{
    private WorldPanel _panel;
    private MenuModel _menuModel;
    private SettingsController _settingsController;
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _menuModel = App.Get<MenuModel>();
        _settingsController = App.Get<SettingsController>();
        _settingsModel = App.Get<SettingsModel>();

        _menuModel.OnScreenChanged += UpdateVisibility;
    }

    private void Start()
    {
        _panel.Find<Slider>("volume").RegisterValueChangedCallback(change => _settingsController.SetVolume(change.newValue));
        _panel.Find<Toggle>("vibration").RegisterValueChangedCallback(change => _settingsController.SetVibration(change.newValue));
        _panel.Find<Toggle>("comfort").RegisterValueChangedCallback(change => _settingsController.SetComfortVignette(change.newValue));
        _panel.Find<Button>("tutorial").clicked += App.Get<PlayerStateController>().ReplayTutorial;
        _panel.Find<Button>("back").clicked += App.Get<MenuController>().CloseSettings;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= UpdateVisibility;
    }

    private void UpdateVisibility(MenuScreen screen)
    {
        if (screen == MenuScreen.Settings)
        {
            _panel.Find<Slider>("volume").SetValueWithoutNotify(_settingsModel.Volume);
            _panel.Find<Toggle>("vibration").SetValueWithoutNotify(_settingsModel.Vibration);
            _panel.Find<Toggle>("comfort").SetValueWithoutNotify(_settingsModel.ComfortVignette);
        }
        else if (_panel.IsVisible)
        {
            _settingsController.Save();
        }

        _panel.SetVisible(screen == MenuScreen.Settings);
    }
}
