using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Comfort;

/// <summary>
/// Darkens the edges of the view while the galaxy rushes past the player. Movement at the edges of the view causes
/// most of the motion sickness when the player stands still.
/// </summary>
[RequireComponent(typeof(TunnelingVignetteController), typeof(MeshRenderer))]
public class GalaxyZoomVignetteView : MonoBehaviour, ITunnelingVignetteProvider
{
    private TunnelingVignetteController _vignette;
    private MeshRenderer _renderer;
    private GalaxyModel _galaxyModel;
    private SettingsModel _settingsModel;

    // Null makes the controller use its own default parameters.
    public VignetteParameters vignetteParameters => null;

    private void Awake()
    {
        _vignette = GetComponent<TunnelingVignetteController>();
        _renderer = GetComponent<MeshRenderer>();
        _galaxyModel = App.Get<GalaxyModel>();
        _settingsModel = App.Get<SettingsModel>();
        _galaxyModel.OnZoomStarted += Show;
        _galaxyModel.OnZoomCompleted += Hide;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomStarted -= Show;
        _galaxyModel.OnZoomCompleted -= Hide;
    }

    private void LateUpdate()
    {
        // Fully open it is invisible, but the headset would still draw it over the whole view.
        _renderer.enabled = _vignette.currentParameters.apertureSize < 1;
    }

    private void Show()
    {
        if (_settingsModel.ComfortVignette)
            _vignette.BeginTunnelingVignette(this);
    }

    private void Hide() => _vignette.EndTunnelingVignette(this);
}
