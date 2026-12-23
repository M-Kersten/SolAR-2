using UnityEngine;
using UnityEngine.Android;
using UnityEngine.XR.ARFoundation;

/// <summary>
/// Looks for tables and floors while the player places the solar system. The headset only shares its room scan after
/// the player allows it. Without that, the placement cursor stays on the floor.
/// </summary>
[RequireComponent(typeof(ARPlaneManager))]
public class SolarPlaneView : MonoBehaviour
{
    private const string ScenePermission = "com.oculus.permission.USE_SCENE";

    private ARPlaneManager _planeManager;
    private GalaxyModel _galaxyModel;
    private PlacementModel _placementModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _planeManager = GetComponent<ARPlaneManager>();
        _galaxyModel = App.Get<GalaxyModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _galaxyModel.OnStartGame += FindPlanes;
        _placementModel.OnSolarSystemPlaced += StopFindingPlanes;
    }

    private void OnDestroy()
    {
        _galaxyModel.OnStartGame -= FindPlanes;
        _placementModel.OnSolarSystemPlaced -= StopFindingPlanes;
    }

    private void FindPlanes()
    {
        if (Permission.HasUserAuthorizedPermission(ScenePermission))
        {
            _planeManager.enabled = true;
            return;
        }

        var callbacks = new PermissionCallbacks();
        // The player may answer after placing the solar system, when planes are no longer needed.
        callbacks.PermissionGranted += _ => _planeManager.enabled = _playerStateModel.CurrentPlayerState == PlayerState.Placing;
        Permission.RequestUserPermission(ScenePermission, callbacks);
    }

    private void StopFindingPlanes()
    {
        _planeManager.enabled = false;
    }
}
