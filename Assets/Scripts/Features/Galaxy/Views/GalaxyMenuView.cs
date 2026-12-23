using Michsky.UI.ModernUIPack;
using UnityEngine;
using UnityEngine.UI;

public class GalaxyMenuView : MonoBehaviour
{
    public Button SettingsButton;
    public Button BuyButton;
    public Button[] BackButtons;

    public ModalWindowManager SettingsWindow;
    public ModalWindowManager BuyWindow;

    private GalaxyController _galaxyController;
    private GalaxyModel _galaxyModel;

    private void Awake()
    {
        _galaxyController = App.Get<GalaxyController>();
        _galaxyModel = App.Get<GalaxyModel>();
        _galaxyModel.OnZoomInComplete += OpenSelectedWindow;

        foreach (var backButton in BackButtons)
            backButton.onClick.AddListener(GoBack);
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomInComplete -= OpenSelectedWindow;
    }

    private void OpenSelectedWindow()
    {
        switch (_galaxyModel.SelectedGalaxyButtonType)
        {
            case GalaxyButtonType.Settings:
                SettingsWindow.OpenWindow();
                break;
            case GalaxyButtonType.Buy:
                BuyWindow.OpenWindow();
                break;
        }
    }

    private void GoBack()
    {
        var openedBuyWindow = _galaxyModel.SelectedGalaxyButtonType == GalaxyButtonType.Buy;
        (openedBuyWindow ? BuyWindow : SettingsWindow).CloseWindow();
        _galaxyController.ZoomOutGalaxy((openedBuyWindow ? BuyButton : SettingsButton).transform);
    }
}
