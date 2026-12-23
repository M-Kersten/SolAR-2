using UnityEngine;
using UnityEngine.UI;

public class PlacementCanvasView : MonoBehaviour
{
    public CanvasGroup CanvasGroup;
    public Button PlaceButton;

    private GalaxyModel _galaxyModel;
    private PlacementModel _placementModel;

    private void Awake()
    {
        _galaxyModel = App.Get<GalaxyModel>();
        _placementModel = App.Get<PlacementModel>();
        _galaxyModel.OnStartGame += Show;
        _placementModel.OnSolarSystemMoved += ShowPlaceButton;
        _placementModel.OnSolarSystemPlaced += Hide;

        Hide();
        PlaceButton.gameObject.SetActive(false);
    }

    private void OnDestroy()
    {
        _galaxyModel.OnStartGame -= Show;
        _placementModel.OnSolarSystemMoved -= ShowPlaceButton;
        _placementModel.OnSolarSystemPlaced -= Hide;
    }

    private void Show() => CanvasGroup.SetVisible(true);

    private void Hide() => CanvasGroup.SetVisible(false);

    private void ShowPlaceButton() => PlaceButton.gameObject.SetActive(true);
}
