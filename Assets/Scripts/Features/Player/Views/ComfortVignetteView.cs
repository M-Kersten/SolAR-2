using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Comfort;

/// <summary>
/// Darkens the edges of the view while the player leaves the kiosk. Movement at the edges of the view causes most of the
/// motion sickness when the player stands still. It also shows for a moment when the player switches it on.
/// </summary>
[RequireComponent(typeof(TunnelingVignetteController), typeof(MeshRenderer))]
public class ComfortVignetteView : MonoBehaviour, ITunnelingVignetteProvider
{
    private const float PreviewDuration = .9f;
    /// <summary>After the ticket is out, so that it stays in sight.</summary>
    private const float DepartureDelay = .7f;

    private TunnelingVignetteController _vignette;
    private MeshRenderer _renderer;
    private KioskModel _kioskModel;
    private PlayerStateModel _playerStateModel;
    private SettingsModel _settingsModel;
    private Tween _timer;
    private bool _wasOn;

    // Null makes the controller use its own default parameters.
    public VignetteParameters vignetteParameters => null;

    private void Awake()
    {
        _vignette = GetComponent<TunnelingVignetteController>();
        _renderer = GetComponent<MeshRenderer>();
        _kioskModel = App.Get<KioskModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _settingsModel = App.Get<SettingsModel>();

        _kioskModel.OnTicketPrinted += ShowOnDeparture;
        _playerStateModel.OnStateChanged += Hide;
        _settingsModel.OnChanged += Preview;
    }

    private void Start() => _wasOn = _settingsModel.ComfortVignette;

    private void OnDestroy()
    {
        _kioskModel.OnTicketPrinted -= ShowOnDeparture;
        _playerStateModel.OnStateChanged -= Hide;
        _settingsModel.OnChanged -= Preview;
    }

    private void LateUpdate()
    {
        // Fully open it is invisible, but the headset would still draw it over the whole view.
        _renderer.enabled = _vignette.currentParameters.apertureSize < 1;
    }

    private void ShowOnDeparture()
    {
        if (_settingsModel.ComfortVignette)
            Wait(DepartureDelay, Show);
    }

    private void Preview()
    {
        var isOn = _settingsModel.ComfortVignette;
        if (isOn == _wasOn)
            return;

        _wasOn = isOn;
        Hide();
        if (!isOn)
            return;

        Show();
        Wait(PreviewDuration, Hide);
    }

    private void Wait(float duration, TweenCallback action)
    {
        _timer.Kill();
        _timer = DOVirtual.DelayedCall(duration, action).SetLink(gameObject);
    }

    private void Show() => _vignette.BeginTunnelingVignette(this);

    private void Hide(PlayerState state) => Hide();

    private void Hide()
    {
        _timer.Kill();
        _vignette.EndTunnelingVignette(this);
    }
}
