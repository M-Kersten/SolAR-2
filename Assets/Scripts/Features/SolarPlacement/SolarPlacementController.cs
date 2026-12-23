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
        switch (state)
        {
            case PlayerState.Placing when _solarSystem == null:
                Spawn();
                break;
            case PlayerState.Placing:
                _solarSystem.StartPlacing();
                break;
            case PlayerState.Space when _solarSystem.IsPlacing:
                _solarSystem.StopPlacing();
                _dialogController.WellDone();
                break;
            case PlayerState.Intro or PlayerState.Tutorial when _solarSystem != null:
                Destroy(_solarSystem.gameObject);
                _solarSystem = null;
                break;
        }
    }

    private void Spawn()
    {
        var spot = _playerRig.InFront(_placementModel.SpawnDistance, _placementModel.SpawnDrop);
        _solarSystem = Instantiate(_placementModel.SolarSystem, spot.position, spot.rotation);
        _solarSystem.OnFirstGrabbed += OnFirstGrabbed;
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
