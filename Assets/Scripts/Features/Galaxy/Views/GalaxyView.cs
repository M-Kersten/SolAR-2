using DG.Tweening;
using UnityEngine;

public class GalaxyView : MonoBehaviour
{
    private const float StarGrowth = 3;

    public GameObject Star;

    private GalaxyController _galaxyController;
    private GalaxyModel _galaxyModel;

    private void Awake()
    {
        _galaxyController = App.Get<GalaxyController>();
        _galaxyModel = App.Get<GalaxyModel>();
        _galaxyModel.OnZoomInStart += ZoomIn;
        _galaxyModel.OnZoomOutStart += ZoomOut;
        _galaxyModel.OnUncoupleStar += UncoupleStar;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomInStart -= ZoomIn;
        _galaxyModel.OnZoomOutStart -= ZoomOut;
        _galaxyModel.OnUncoupleStar -= UncoupleStar;
    }

    private void UncoupleStar()
    {
        Star.transform.SetParent(transform);
        Star.transform.DOScale(Star.transform.localScale * StarGrowth, _galaxyModel.ZoomInDuration)
            .SetEase(Ease.InOutSine)
            .SetLink(gameObject);
    }

    private void ZoomIn(Vector3 pivot)
    {
        ScaleTo(transform.localScale.x * _galaxyModel.ScaleAmount, pivot, _galaxyController.ZoomedIn);
    }

    private void ZoomOut(Vector3 pivot)
    {
        ScaleTo(transform.localScale.x / _galaxyModel.ScaleAmount, pivot, _galaxyController.ZoomedOut);
    }

    private void ScaleTo(float scale, Vector3 pivot, TweenCallback onComplete)
    {
        DOVirtual.Float(transform.localScale.x, scale, _galaxyModel.ZoomInDuration,
                value => gameObject.ScaleFromPivot(pivot, Vector3.one * value))
            .SetEase(Ease.InOutQuart)
            .OnComplete(onComplete)
            .SetLink(gameObject);
    }
}
