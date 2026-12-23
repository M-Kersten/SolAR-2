using System;
using UnityEngine;
using UnityEngine.XR.ARFoundation;

/// <summary>
/// Switches the headset camera between the real room and the skybox. The headset draws passthrough behind every pixel
/// that the camera leaves transparent, so a clear colour with alpha 0 shows the room.
/// </summary>
[RequireComponent(typeof(Camera), typeof(ARCameraManager))]
public class PassthroughView : MonoBehaviour
{
    [SerializeField, Tooltip("States that show the real room. Every other state shows the skybox")]
    private PlayerState[] _passthroughStates = { PlayerState.Intro, PlayerState.Placing };

    private Camera _camera;
    private ARCameraManager _cameraManager;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _camera = GetComponent<Camera>();
        _cameraManager = GetComponent<ARCameraManager>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _playerStateModel.OnStateChanged += Apply;
        Apply(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= Apply;
    }

    private void Apply(PlayerState state)
    {
        var showRoom = Array.IndexOf(_passthroughStates, state) >= 0;
        _cameraManager.enabled = showRoom;
        _camera.clearFlags = showRoom ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox;
        _camera.backgroundColor = Color.clear;
    }
}
