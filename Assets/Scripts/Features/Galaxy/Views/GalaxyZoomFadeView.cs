using DG.Tweening;
using SpaceGraphicsToolkit.Starfield;
using UnityEngine;

/// <summary>
/// Fades a layer of clouds out while the galaxy zooms in. Up close every cloud fills the view, and dozens of
/// see-through layers on top of each other are too much for the headset.
/// </summary>
[RequireComponent(typeof(SgtStarfield))]
public class GalaxyZoomFadeView : MonoBehaviour
{
    [SerializeField, Range(0, 1), Tooltip("Part of the zoom the fade takes, while the clouds are still small")]
    private float _fadePart = .4f;

    private SgtStarfield _clouds;
    private GalaxyModel _galaxyModel;
    private float _brightness;
    private Tween _fade;

    private void Awake()
    {
        _clouds = GetComponent<SgtStarfield>();
        _brightness = _clouds.Brightness;
        _galaxyModel = App.Get<GalaxyModel>();
        _galaxyModel.OnZoomInStart += FadeOut;
        _galaxyModel.OnZoomOutStart += FadeIn;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomInStart -= FadeOut;
        _galaxyModel.OnZoomOutStart -= FadeIn;
    }

    private void FadeOut(Vector3 pivot)
    {
        FadeTo(0, 0).OnComplete(() => _clouds.enabled = false);
    }

    private void FadeIn()
    {
        FadeTo(_brightness, _galaxyModel.ZoomInDuration * (1 - _fadePart)).OnStart(() => _clouds.enabled = true);
    }

    private Tween FadeTo(float brightness, float delay)
    {
        _fade.Kill();
        _fade = DOVirtual.Float(_clouds.Brightness, brightness, _galaxyModel.ZoomInDuration * _fadePart, value => _clouds.Brightness = value)
            .SetDelay(delay)
            .SetLink(gameObject);
        return _fade;
    }
}
