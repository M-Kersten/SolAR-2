using UnityEngine;

public class SolarPlacementController : MonoBehaviour
{
    private DialogController _dialogController;
    private FaderModel _faderModel;
    private GalaxyModel _galaxyModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SolarSystemController _solarSystemController;

    private SolarPlacementView _solarSystem;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _galaxyModel = App.Get<GalaxyModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _solarSystemController = App.Get<SolarSystemController>();

        _galaxyModel.OnStartGame += StartPlacing;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnStartGame -= StartPlacing;
    }

    private void StartPlacing()
    {
        var forward = _playerRig.FlatForward;
        var position = _playerRig.Camera.transform.position
            + forward * _placementModel.SpawnDistance
            + Vector3.down * _placementModel.SpawnDrop;

        _solarSystem = Instantiate(_placementModel.SolarSystem, position, Quaternion.LookRotation(forward));
        _solarSystem.OnFirstGrabbed += OnFirstGrabbed;
    }

    private void OnFirstGrabbed()
    {
        _placementModel.MovedSolarSystem();
        _dialogController.ExplainPlacement();
    }

    public void Place()
    {
        _faderModel.FadeThrough(() =>
        {
            _solarSystem.StopPlacing();
            _placementModel.PlaceSolarSystem();
            _solarSystemController.SpawnPlanets();
            _playerStateModel.UpdateState(PlayerState.Space);
            _dialogController.WellDone();
        });
    }
}
