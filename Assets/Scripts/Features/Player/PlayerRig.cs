using System;
using System.Collections;
using System.Collections.Generic;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;
using UnityEngine.XR;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The player in the scene. The headset drives the camera, so anything that moves the player moves the XR Origin.
/// </summary>
[RequireComponent(typeof(XROrigin))]
public class PlayerRig : MonoBehaviour
{
    /// <summary>What is further to the side than this, in degrees, the player only sees when they look around.</summary>
    public const float FurthestAside = 60;

    private const float TrackingTimeout = 2;
    private const float Clearance = .1f;

    // Between a landmark and the middle of a sign, in degrees: half a sign, the width of the pointer, and the hand that
    // points is not between the eyes but beside them
    private const float EnoughRoom = 30;
    private const float AsideStep = 1;

    private readonly List<XRInputSubsystem> _inputSubsystems = new();
    private XROrigin _origin;
    private HapticImpulsePlayer[] _controllerMotors;
    private NearFarInteractor[] _pointers;
    private LandmarkModel _landmarkModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private Pose _poseInSpace;
    private bool _onSurface;

    /// <summary>The player pressed the button of the headset that puts them in the middle again, so their pose has jumped.</summary>
    public event Action OnRecentered;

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
        _controllerMotors = GetComponentsInChildren<HapticImpulsePlayer>(true);
        _pointers = GetComponentsInChildren<NearFarInteractor>(true);
        _landmarkModel = App.Get<LandmarkModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _planetModel.OnSpawnedOnPlanet += LandOn;
        _landmarkModel.OnTravelled += StandOn;
        _playerStateModel.OnStateChanged += OnStateChanged;
    }

    private IEnumerator Start()
    {
        SubsystemManager.GetSubsystems(_inputSubsystems);
        foreach (var subsystem in _inputSubsystems)
            subsystem.trackingOriginUpdated += OnTrackingOriginUpdated;

        // Until the headset reports a pose, the camera is still where the scene file put it.
        var timeout = Time.realtimeSinceStartup + TrackingTimeout;
        yield return new WaitUntil(() => IsHeadTracked() || Time.realtimeSinceStartup > timeout);
        yield return null;
        FaceIntro();
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= LandOn;
        _landmarkModel.OnTravelled -= StandOn;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        foreach (var subsystem in _inputSubsystems)
            subsystem.trackingOriginUpdated -= OnTrackingOriginUpdated;
    }

    private static bool IsHeadTracked()
    {
        var headset = InputSystem.GetDevice<XRHMD>();
        return headset != null && headset.isTracked.isPressed;
    }

    /// <summary>
    /// The kiosk stands in front of the scene origin, which is at eye level, so put the player's eyes there.
    /// </summary>
    private void FaceIntro()
    {
        _origin.MatchOriginUpCameraForward(Vector3.up, Vector3.forward);
        _origin.MoveCameraToWorldLocation(Vector3.zero);
    }

    private void OnTrackingOriginUpdated(XRInputSubsystem subsystem) => StartCoroutine(RecenterNextFrame());

    /// <summary>The camera gets its new pose a frame later.</summary>
    private IEnumerator RecenterNextFrame()
    {
        yield return null;
        if (_playerStateModel.CurrentPlayerState == PlayerState.Intro)
            FaceIntro();

        OnRecentered?.Invoke();
    }

    /// <summary>
    /// A spot around the player, a bit below eye level and turned to them. The angle goes to the right.
    /// </summary>
    public Pose InFront(float distance, float drop, float angle = 0) => Around(FlatForward, distance, drop, angle);

    /// <summary>The same, but for a player who looks at the target.</summary>
    public Pose Toward(Vector3 target, float distance, float drop, float angle)
    {
        return Around(FlatDirectionTo(target), distance, drop, angle);
    }

    /// <summary>
    /// A spot for a sign beside what the player looks at. It moves further to the side when it is in front of a landmark,
    /// because then the player can't point at that landmark. It never goes so far that the player doesn't see it.
    /// </summary>
    public Pose Beside(Vector3 ahead, float distance, float drop, float angle)
    {
        var best = angle;
        var mostRoom = 0f;
        for (var aside = Mathf.Abs(angle); aside <= FurthestAside && mostRoom < EnoughRoom; aside += AsideStep)
        {
            var candidate = aside * Mathf.Sign(angle);
            var room = RoomAround(Quaternion.AngleAxis(candidate, Vector3.up) * ahead);
            if (room <= mostRoom)
                continue;

            best = candidate;
            mostRoom = room;
        }

        return Around(ahead, distance, drop, best);
    }

    /// <summary>The angle to the nearest landmark that the player can go to.</summary>
    private float RoomAround(Vector3 direction)
    {
        var room = 180f;
        foreach (var landmark in _landmarkModel.All)
        {
            if (landmark != _landmarkModel.Current)
                room = Mathf.Min(room, Vector3.Angle(direction, FlatDirectionTo(landmark.Middle)));
        }

        return room;
    }

    /// <summary>Without looking up or down.</summary>
    public Vector3 FlatDirectionTo(Vector3 target) => Vector3.ProjectOnPlane(target - Camera.transform.position, Vector3.up).normalized;

    private Pose Around(Vector3 middle, float distance, float drop, float angle)
    {
        var forward = Quaternion.AngleAxis(angle, Vector3.up) * middle;
        return new Pose(Camera.transform.position + forward * distance + Vector3.down * drop, Quaternion.LookRotation(forward));
    }

    /// <summary>
    /// How far away something can hang from the player before a planet or the robot is in front of it. It is less than the
    /// distance when something is in the way.
    /// </summary>
    public float FreeDistance(Vector3 direction, float distance, float radius, Transform ignored = null)
    {
        var free = distance;
        foreach (var hit in Physics.SphereCastAll(Camera.transform.position, radius, direction, distance + radius))
        {
            // What touches the player from the start has no distance
            var isInTheWay = hit.distance > 0 && !MakesRoom(hit.collider)
                && !(ignored != null && hit.transform.IsChildOf(ignored));
            if (isInTheWay)
                free = Mathf.Min(free, hit.distance - Clearance);
        }

        return free;
    }

    /// <summary>A panel and the passport are on their way out when something else needs a place.</summary>
    private static bool MakesRoom(Collider collider)
    {
        return collider.TryGetComponent<WorldPanel>(out _) || collider.GetComponentInParent<PassportView>() != null;
    }

    /// <summary>What points for this hand: its controller, or the hand itself. Null when the headset sees neither.</summary>
    public NearFarInteractor PointerOf(InteractorHandedness hand)
    {
        foreach (var pointer in _pointers)
            if (pointer.isActiveAndEnabled && pointer.handedness == hand)
                return pointer;

        return null;
    }

    /// <summary>Both controllers buzz, for something that doesn't come from one hand.</summary>
    public void Vibrate(float strength, float duration)
    {
        foreach (var motor in _controllerMotors)
            if (motor.isActiveAndEnabled)
                motor.SendHapticImpulse(strength, duration);
    }

    public void SetVibration(bool isOn)
    {
        foreach (var motor in _controllerMotors)
            motor.enabled = isOn;
    }

    private void LandOn(Vector3 ground)
    {
        // The player can land again on the same planet, after a recenter
        if (!_onSurface)
            _poseInSpace = transform.GetWorldPose();
        _onSurface = true;
        StandOn(ground);
    }

    /// <summary>
    /// Turns the player around, for a place that can't turn itself. Only in the dark, or they get dizzy.
    /// </summary>
    public void Face(Vector3 direction) => _origin.MatchOriginUpCameraForward(Vector3.up, direction);

    /// <summary>Only the ground changes: the player keeps looking in the same direction, or they lose their bearings.</summary>
    private void StandOn(Vector3 ground)
    {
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

        if (state == PlayerState.Intro)
            FaceIntro();
    }
}
