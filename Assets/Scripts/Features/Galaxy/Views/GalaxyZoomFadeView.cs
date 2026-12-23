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
        _galaxyModel.OnZoomStarted += FadeOut;
        _galaxyModel.OnReset += Restore;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomStarted -= FadeOut;
        _galaxyModel.OnReset -= Restore;
    }

    private void FadeOut()
    {
        _fade = DOVirtual.Float(_brightness, 0, _galaxyModel.ZoomInDuration * _fadePart, value => _clouds.Brightness = value)
            .OnComplete(() => _clouds.enabled = false)
            .SetLink(gameObject);
    }

    private void Restore()
    {
        _fade.Kill();
        _clouds.Brightness = _brightness;
        _clouds.enabled = true;
    }
}
