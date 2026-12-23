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
        _overviewPosition = transform.position;
        _overviewScale = transform.localScale.x;
        var zoomedPosition = pivot + (_overviewPosition - pivot) * _galaxyModel.ScaleAmount;
        MoveTo(zoomedPosition, _overviewScale * _galaxyModel.ScaleAmount, _galaxyController.ZoomedIn);
    }

    /// <summary>
    /// Goes back to where the zoom started. The button that was the pivot cannot tell: it turns along with the galaxy.
    /// </summary>
    private void ZoomOut()
    {
        MoveTo(_overviewPosition, _overviewScale, _galaxyController.ZoomedOut);
    }

    private void MoveTo(Vector3 position, float scale, TweenCallback onComplete)
    {
        var startPosition = transform.position;
        var startScale = transform.localScale.x;

        // Moving in step with the scale is the same as scaling around a fixed point.
        DOVirtual.Float(0, 1, _galaxyModel.ZoomInDuration, progress =>
            {
                transform.position = Vector3.Lerp(startPosition, position, progress);
                transform.localScale = Vector3.one * Mathf.Lerp(startScale, scale, progress);
            })
            .SetEase(Ease.InOutQuart)
            .OnComplete(onComplete)
            .SetLink(gameObject);
    }
}
