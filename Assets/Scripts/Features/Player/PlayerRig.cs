using System.Collections;
using System.Collections.Generic;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;
using UnityEngine.XR;

/// <summary>
/// The player in the scene. The headset drives the camera, so anything that moves the player moves the XR Origin.
/// </summary>
[RequireComponent(typeof(XROrigin))]
public class PlayerRig : MonoBehaviour
{
    private const float TrackingTimeout = 2;

    private readonly List<XRInputSubsystem> _inputSubsystems = new();
    private XROrigin _origin;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private Pose _poseInSpace;
    private bool _onSurface;

    public Camera Camera => _origin.Camera;

    /// <summary>World height of the real floor: the rig uses floor-level tracking.</summary>
    public float FloorHeight => transform.position.y;

    /// <summary>What headset, hand and controller positions are relative to.</summary>
    public Pose TrackingSpace => _origin.CameraFloorOffsetObject.transform.GetWorldPose();

    /// <summary>Where the player is heading, without looking up or down.</summary>
    public Vector3 FlatForward => Vector3.ProjectOnPlane(Camera.transform.forward, Vector3.up).normalized;

    private void Awake()
    {
        _origin = GetComponent<XROrigin>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _planetModel.OnSpawnedOnPlanet += LandOn;
        _playerStateModel.OnStateChanged += OnStateChanged;
    }

    private IEnumerator Start()
    {
        SubsystemManager.GetSubsystems(_inputSubsystems);
        foreach (var subsystem in _inputSubsystems)
            subsystem.trackingOriginUpdated += OnRecentered;

        // Until the headset reports a pose, the camera is still where the scene file put it.
        var timeout = Time.realtimeSinceStartup + TrackingTimeout;
        yield return new WaitUntil(() => IsHeadTracked() || Time.realtimeSinceStartup > timeout);
        yield return null;
        FaceIntro();
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= LandOn;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        foreach (var subsystem in _inputSubsystems)
            subsystem.trackingOriginUpdated -= OnRecentered;
    }

    private static bool IsHeadTracked()
    {
        var headset = InputSystem.GetDevice<XRHMD>();
        return headset != null && headset.isTracked.isPressed;
    }

    /// <summary>
    /// The galaxy, menu and tutorial are laid out around the scene origin at eye level, so put the player's eyes there.
    /// </summary>
    private void FaceIntro()
    {
        _origin.MatchOriginUpCameraForward(Vector3.up, Vector3.forward);
        _origin.MoveCameraToWorldLocation(Vector3.zero);
    }

    private void OnRecentered(XRInputSubsystem subsystem)
    {
        if (_playerStateModel.CurrentPlayerState is PlayerState.Intro or PlayerState.Tutorial)
            StartCoroutine(FaceIntroNextFrame());
    }

    private IEnumerator FaceIntroNextFrame()
    {
        yield return null;
        FaceIntro();
    }

    /// <summary>
    /// A spot around the player, a bit below eye level and turned to them. The angle goes to the right.
    /// </summary>
    public Pose InFront(float distance, float drop, float angle = 0)
    {
        var forward = Quaternion.AngleAxis(angle, Vector3.up) * FlatForward;
        return new Pose(Camera.transform.position + forward * distance + Vector3.down * drop, Quaternion.LookRotation(forward));
    }

    private void LandOn(Vector3 ground)
    {
        _poseInSpace = transform.GetWorldPose();
        _onSurface = true;

        var head = Camera.transform.position;
        transform.position += new Vector3(ground.x - head.x, ground.y - FloorHeight, ground.z - head.z);
    }

    private void OnStateChanged(PlayerState state)
    {
        if (_onSurface && state != PlayerState.Surface)
        {
            _onSurface = false;
            transform.SetPositionAndRotation(_poseInSpace.position, _poseInSpace.rotation);
        }

        if (state is PlayerState.Intro or PlayerState.Tutorial)
            FaceIntro();
    }
}
