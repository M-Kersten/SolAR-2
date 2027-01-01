using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>A place on a planet that the player can see from far away, point at and travel to.</summary>
[RequireComponent(typeof(XRSimpleInteractable))]
public class LandmarkView : MonoBehaviour
{
    /// <summary>
    /// The pointer ends after 10 metres. The target of a landmark that is further away floats in front of it: for the
    /// player it is in the same place.
    /// </summary>
    private const float Reach = 8;
    // Seen by the player, from the middle to the edge in degrees. A hand is never quite still
    private const float SmallestTargetAngle = 4;
    private const float TargetMargin = 1.2f;
    // At a distance of Reach, with its twine
    private const float TagLength = 1.25f;
    // How far the tag of somebody nearby may be below the eyes of the player, for every metre away. Lower is the railing
    private const float LowestNearbyTag = .15f;

    public LandmarkInfo Info;

    [SerializeField, Tooltip("What the player points at. Put it in the middle of the landmark")]
    private SphereCollider _target;

    [SerializeField, Tooltip("From the middle to the edge of what the player sees, in metres")]
    private float _radius = 1;

    [SerializeField, Tooltip("Next to where the player stands, so there is no need to travel")]
    private bool _isNearby;

    [SerializeField, Tooltip("A loose thing, like a balloon: the circle goes around all of it. On land it marks a spot, because around a whole mountain it would be huge")]
    private bool _isLoose;

    [SerializeField, Tooltip("How far from the middle the player arrives, on the side where they come from")]
    private float _arrivalDistance = 4;

    [SerializeField, Tooltip("For a landmark where the player always arrives in the same place")]
    private Transform _arrivalSpot;

    [SerializeField, Tooltip("What the player looks at when they arrive. Empty when that is the landmark itself")]
    private Transform _sight;

    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameModel _minigameModel;
    private PlanetSurfaceView _surface;
    private PlayerRig _playerRig;
    private Vector3 _middle;
    /// <summary>The player stands on painted ground, so nothing can hang lower than that, also when the landmark is far below.</summary>
    private bool _isAbovePaintedGround;

    public bool IsNearby => _isNearby;
    /// <summary>The player sees all of it at once, and not a part of the land.</summary>
    public bool IsLoose => _isLoose;
    /// <summary>From the middle to the edge of what the player sees, in metres.</summary>
    public float Radius => _radius;
    /// <summary>What the player points at.</summary>
    public Collider Target => _target;
    /// <summary>The middle of the real landmark. A painted place turns when the player lands, and takes it along.</summary>
    public Vector3 Middle => transform.TransformPoint(_middle);
    public Vector3 Sight => _sight != null ? _sight.position : Middle;
    /// <summary>The player knows who it is, and it has something to say itself. So the robot is quiet when they point at it.</summary>
    public bool SpeaksForItself { get; set; }
    /// <summary>
    /// The lower edge of the landmark as the player sees it, close enough for a tag that they can read, and high enough to
    /// keep that tag out of the ground.
    /// </summary>
    public Vector3 TagSpot { get; private set; }

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameModel = App.Get<MinigameModel>();
        _playerRig = App.Get<PlayerRig>();
        _surface = GetComponentInParent<PlanetSurfaceView>();
        _isAbovePaintedGround = GetComponentInParent<PaintedSpot>(true) is { PainterHeight: > 0 };
        _middle = transform.InverseTransformPoint(_target.transform.position);

        var controller = App.Get<LandmarkController>();
        var interactable = GetComponent<XRSimpleInteractable>();
        interactable.firstHoverEntered.AddListener(_ => controller.PointAt(this));
        interactable.lastHoverExited.AddListener(_ => controller.StopPointingAt(this));
        interactable.selectEntered.AddListener(_ => controller.Invite(this));
    }

    private void Update()
    {
        _target.enabled = _landmarkModel.IsOpen(this) && _landmarkModel.Current != this && !_landmarkModel.IsSailing
            && !_menuModel.IsOpen && !_minigameModel.HidesLandmarks && !_playerRig.HasBusyHands;

        var eyes = _playerRig.Camera.transform.position;
        var distance = Vector3.Distance(eyes, Middle);
        var nearby = Mathf.Min(1, Reach / distance);
        var smallestRadius = distance * Mathf.Tan(SmallestTargetAngle * Mathf.Deg2Rad);

        _target.transform.position = Vector3.Lerp(eyes, Middle, nearby);
        _target.radius = Mathf.Max(_radius * TargetMargin, smallestRadius) * nearby;

        TagSpot = _isNearby ? InFrontOfNeighbor(eyes, distance) : BelowLandmark(nearby, distance);
    }

    private Vector3 BelowLandmark(float nearby, float distance)
    {
        var spot = _target.transform.position + Vector3.down * (_radius * nearby);
        var ground = _surface.GroundAt(spot);
        // From a deck in the sky there is no ground, and a landmark can be far below
        if (_isAbovePaintedGround || Middle.y > ground)
            spot.y = Mathf.Max(spot.y, ground + TagLength * Mathf.Min(1, distance / Reach));
        return spot;
    }

    private Vector3 InFrontOfNeighbor(Vector3 eyes, float distance)
    {
        var spot = Vector3.Lerp(Middle, eyes, _radius / distance);
        spot.y = Mathf.Max(spot.y - _radius, eyes.y - LowestNearbyTag * distance);
        return spot;
    }

    /// <summary>
    /// The ground where the player comes to stand. That is straight ahead of them, so they don't have to be turned around.
    /// </summary>
    public Vector3 ArrivalSpot()
    {
        var spot = _arrivalSpot != null ? _arrivalSpot.position : InFrontOfLandmark();
        spot.y = _surface.GroundAt(spot);
        return spot;
    }

    private Vector3 InFrontOfLandmark()
    {
        var toPlayer = Vector3.ProjectOnPlane(_playerRig.Camera.transform.position - Middle, Vector3.up);
        return Middle + toPlayer.normalized * _arrivalDistance;
    }
}
