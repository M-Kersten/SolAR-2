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
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _planeManager = GetComponent<ARPlaneManager>();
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
            FindPlanes();
        else
            _planeManager.enabled = false;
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
}
