using DG.Tweening;
using UnityEngine;

public class GalaxyView : MonoBehaviour
{
    private const float StarGrowth = 3;

    public GameObject Star;

    private GalaxyController _galaxyController;
    private GalaxyModel _galaxyModel;
    private Vector3 _overviewPosition;
    private float _overviewScale;
    private Transform _starParent;
    private Vector3 _starPosition;
    private Vector3 _starScale;
    private Sequence _zoom;

    private void Awake()
    {
        _galaxyController = App.Get<GalaxyController>();
        _galaxyModel = App.Get<GalaxyModel>();

        _overviewPosition = transform.position;
        _overviewScale = transform.localScale.x;
        _starParent = Star.transform.parent;
        _starPosition = Star.transform.localPosition;
        _starScale = Star.transform.localScale;

        _galaxyModel.OnZoomStarted += ZoomIn;
        _galaxyModel.OnReset += Restore;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomStarted -= ZoomIn;
        _galaxyModel.OnReset -= Restore;
    }

    private void ZoomIn()
    {
        // Loose from the turning galaxy, so the star stays in the middle of the zoom.
        Star.transform.SetParent(transform);

        var pivot = Star.transform.position;
        var zoomedPosition = pivot + (_overviewPosition - pivot) * _galaxyModel.ScaleAmount;
        var zoomedScale = _overviewScale * _galaxyModel.ScaleAmount;

        // Moving in step with the scale is the same as scaling around the star.
        _zoom = DOTween.Sequence()
            .Append(DOVirtual.Float(0, 1, _galaxyModel.ZoomInDuration, progress =>
                {
                    transform.position = Vector3.Lerp(_overviewPosition, zoomedPosition, progress);
                    transform.localScale = Vector3.one * Mathf.Lerp(_overviewScale, zoomedScale, progress);
                })
                .SetEase(Ease.InOutQuart))
            .Join(Star.transform.DOScale(Star.transform.localScale * StarGrowth, _galaxyModel.ZoomInDuration).SetEase(Ease.InOutSine))
            .OnComplete(_galaxyController.ZoomedIn)
            .SetLink(gameObject);
    }

    private void Restore()
    {
        _zoom.Kill();
        transform.position = _overviewPosition;
        transform.localScale = Vector3.one * _overviewScale;
        Star.transform.SetParent(_starParent);
        Star.transform.localPosition = _starPosition;
        Star.transform.localScale = _starScale;
    }
}
