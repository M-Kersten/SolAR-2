using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Comfort;

/// <summary>
/// Darkens the edges of the view while the deck under the player sails, because movement there causes most of the motion
/// sickness when the player stands still. It does the same while something large goes past them. It also shows for a moment
/// when the player switches it on. Not when the kiosk leaves: the player sees their own room then, and that stands still.
/// </summary>
[RequireComponent(typeof(TunnelingVignetteController), typeof(MeshRenderer))]
public class ComfortVignetteView : MonoBehaviour, ITunnelingVignetteProvider
{
    private const float PreviewDuration = .9f;

    // The clouds come past fastest when nothing else is to be seen. So the edges close and open together with them
    private static readonly VignetteParameters WhileSailing = new()
    {
        easeInTime = LandmarkModel.CloudsClosingTime,
        easeOutTime = LandmarkModel.CloudsOpeningTime
    };

    // Slowly through clouds with something in them to look at
    private static readonly VignetteParameters WhileDrifting = new()
    {
        apertureSize = .88f,
        featheringEffect = .3f,
        easeInTime = LandmarkModel.CloudsClosingTime,
        easeOutTime = LandmarkModel.CloudsOpeningTime
    };

    // What goes past the player starts slowly, and the deck stands still in the middle of it. So less darkness is enough
    private static readonly VignetteParameters WhileMoving = new()
    {
        apertureSize = .88f,
        featheringEffect = .3f,
        easeInTime = 1.5f,
        easeOutTime = 1.5f
    };

    private TunnelingVignetteController _vignette;
    private MeshRenderer _renderer;
    private LandmarkModel _landmarkModel;
    private PlayerStateModel _playerStateModel;
    private SettingsModel _settingsModel;
    private PlayerRig _playerRig;
    private Tween _timer;
    private bool _wasOn;
    private bool _isMoving;

    // Null makes the controller use its own default parameters. Those are fast
    public VignetteParameters vignetteParameters { get; private set; }

    private void Awake()
    {
        _vignette = GetComponent<TunnelingVignetteController>();
        _renderer = GetComponent<MeshRenderer>();
        _landmarkModel = App.Get<LandmarkModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _settingsModel = App.Get<SettingsModel>();
        _playerRig = App.Get<PlayerRig>();

        _landmarkModel.OnCloudsClosing += CloseWithClouds;
        _landmarkModel.OnCloudsOpening += OpenWithClouds;
        _playerStateModel.OnStateChanged += Hide;
        _settingsModel.OnChanged += Preview;
    }

    private void Start() => _wasOn = _settingsModel.ComfortVignette;

    private void OnDestroy()
    {
        _landmarkModel.OnCloudsClosing -= CloseWithClouds;
        _landmarkModel.OnCloudsOpening -= OpenWithClouds;
        _playerStateModel.OnStateChanged -= Hide;
        _settingsModel.OnChanged -= Preview;
    }

    private void LateUpdate()
    {
        FollowWorld();
        // Fully open it is invisible, but the headset would still draw it over the whole view.
        _renderer.enabled = _vignette.currentParameters.apertureSize < 1;
    }

    private void FollowWorld()
    {
        var isMoving = _playerRig.IsWorldMoving && _settingsModel.ComfortVignette && !_landmarkModel.IsSailing;
        if (isMoving == _isMoving)
            return;

        _isMoving = isMoving;
        if (isMoving)
            Show(WhileMoving);
        else if (!_landmarkModel.IsSailing)
            Hide(WhileMoving);
    }

    private VignetteParameters OnTheWay => _landmarkModel.IsDrifting ? WhileDrifting : WhileSailing;

    private void CloseWithClouds()
    {
        if (_settingsModel.ComfortVignette)
            Show(OnTheWay);
    }

    private void OpenWithClouds()
    {
        // Switched off on the way, it is already going, and faster
        if (_settingsModel.ComfortVignette)
            Hide(OnTheWay);
    }

    private void Preview()
    {
        var isOn = _settingsModel.ComfortVignette;
        if (isOn == _wasOn)
            return;

        _wasOn = isOn;
        if (!isOn)
        {
            Hide(null);
            return;
        }

        Show(null);
        if (!_landmarkModel.IsSailing)
            _timer = DOVirtual.DelayedCall(PreviewDuration, () => Hide(null)).SetLink(gameObject);
    }

    private void Show(VignetteParameters parameters)
    {
        _timer.Kill();
        vignetteParameters = parameters;
        _vignette.BeginTunnelingVignette(this);
    }

    private void Hide(PlayerState state) => Hide(null);

    private void Hide(VignetteParameters parameters)
    {
        _timer.Kill();
        vignetteParameters = parameters;
        _vignette.EndTunnelingVignette(this);
    }
}
