using UnityEngine;

/// <summary>Owns the solar system: brings it into the room, lets the player place it, and removes it in the main menu.</summary>
public class SolarPlacementController : MonoBehaviour
{
    private DialogController _dialogController;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private SolarPlacementView _solarSystem;

    public bool IsSunHeld => _solarSystem != null && _solarSystem.IsHeld;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += OnStateChanged;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OnStateChanged;
    }

    private void OnStateChanged(PlayerState state)
    {
        if (state == PlayerState.Placing)
            _placementModel.StartPlacing();

        switch (state)
        {
            case PlayerState.Placing when _solarSystem == null || !_solarSystem.HasRisen:
                Prepare();
                _solarSystem.Rise();
                _placementModel.Light = _solarSystem.transform;
                break;
            case PlayerState.Placing:
                _solarSystem.StartPlacing();
                break;
            case PlayerState.Space when _solarSystem.IsPlacing:
                _solarSystem.StopPlacing();
                _dialogController.WellDone();
                break;
            case PlayerState.Intro when _solarSystem != null:
                Destroy(_solarSystem.gameObject);
                _solarSystem = null;
                _placementModel.Light = null;
                break;
        }
    }

    /// <summary>
    /// Brings the solar system into the room, still too small to see. That takes a moment, so when the player keeps seeing
    /// their room it is better to do this before the sun rises.
    /// </summary>
    public void Prepare()
    {
        if (_solarSystem != null)
            return;

        var spot = _playerRig.InFront(_placementModel.SpawnDistance, _placementModel.SpawnDrop);
        _solarSystem = Instantiate(_placementModel.SolarSystem, spot.position, spot.rotation);
        _solarSystem.OnFirstGrabbed += OnFirstGrabbed;
        _placementModel.Spot = spot.position;
    }

    private void OnFirstGrabbed()
    {
        _placementModel.GrabSolarSystem();
        _dialogController.ExplainPlacement();
    }

    public void Place()
    {
        _playerStateController.BackToSpace();
    }
}
