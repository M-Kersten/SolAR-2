using UnityEngine;

[RequireComponent(typeof(Canvas))]
public class GalaxyCanvasView : MonoBehaviour
{
    public CanvasGroup CanvasGroup;

    private GalaxyModel _galaxyModel;

    private void Awake()
    {
        _galaxyModel = App.Get<GalaxyModel>();
        _galaxyModel.OnZoomInStart += Hide;
        _galaxyModel.OnZoomOutComplete += Show;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomInStart -= Hide;
        _galaxyModel.OnZoomOutComplete -= Show;
    }

    private void Hide(Vector3 pivot) => CanvasGroup.SetVisible(false);

    private void Show() => CanvasGroup.SetVisible(true);
}
