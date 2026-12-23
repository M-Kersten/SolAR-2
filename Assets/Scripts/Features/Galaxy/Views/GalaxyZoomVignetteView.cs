using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Comfort;

/// <summary>
/// Darkens the edges of the view while the galaxy rushes past the player. Movement at the edges of the view causes
/// most of the motion sickness when the player stands still.
/// </summary>
[RequireComponent(typeof(TunnelingVignetteController))]
public class GalaxyZoomVignetteView : MonoBehaviour, ITunnelingVignetteProvider
{
    private TunnelingVignetteController _vignette;
    private GalaxyModel _galaxyModel;

    // Null makes the controller use its own default parameters.
    public VignetteParameters vignetteParameters => null;

    private void Awake()
    {
        _vignette = GetComponent<TunnelingVignetteController>();
        _galaxyModel = App.Get<GalaxyModel>();
        _galaxyModel.OnZoomInStart += Show;
        _galaxyModel.OnZoomOutStart += Show;
        _galaxyModel.OnZoomInComplete += Hide;
        _galaxyModel.OnZoomOutComplete += Hide;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnZoomInStart -= Show;
        _galaxyModel.OnZoomOutStart -= Show;
        _galaxyModel.OnZoomInComplete -= Hide;
        _galaxyModel.OnZoomOutComplete -= Hide;
    }

    private void Show(Vector3 pivot) => _vignette.BeginTunnelingVignette(this);

    private void Hide() => _vignette.EndTunnelingVignette(this);
}
