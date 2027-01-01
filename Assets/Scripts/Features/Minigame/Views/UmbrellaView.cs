using System;
using UnityEngine;

/// <summary>
/// What is left of an umbrella of the robot: the handle and the pole, without the cloth. In the hand of the player the pole
/// slides out to where they point, and then somebody else can be the roof. That makes it heavy, so it comes a bit after the
/// hand. When something falls on the roof the pole gives way, because nobody can push the hand of the player back.
/// Moves after the robot, and before the circle around what the robot gives.
/// </summary>
[DefaultExecutionOrder(-5)]
public class UmbrellaView : BackpackThingView
{
    // In metres along the pole. The hand is at 0
    private const float PoleStart = .045f;
    private const float PartLength = .345f;
    /// <summary>A part stays in the one before it for the last bit.</summary>
    private const float PartSlide = .325f;
    private const float SlideDuration = 1;

    private const float FollowSpeed = 24;
    /// <summary>In seconds, that it comes after the hand.</summary>
    private const float Slowness = .12f;
    // In degrees above the horizon. Any lower, and the roof would be in the railing
    private const float LowestAngle = 14;
    private const float HighestAngle = 76;
    /// <summary>In degrees. The roof is this much lower than where the player points, or they would never see what falls on it.</summary>
    private const float BelowAim = 10;
    /// <summary>How much of the movement of the hand is left when the pole has to stay still.</summary>
    private const float SteadyPart = .25f;

    // The pole is drawn to where it has to be, from this many degrees. With help it starts further away and goes almost there
    private const float PullAngle = 16;
    private const float PullAngleWithHelp = 70;
    private const float FullPullAngle = 5;
    private const float Pull = .35f;
    private const float PullWithHelp = .92f;

    // The spring in the pole
    private const float Stiffness = 150;
    private const float Damping = 9;
    private const float HitSpeed = 2.1f;
    private const float MostGiven = .17f;
    private const float HitVibration = .8f;
    private const float HitVibrationDuration = .12f;
    // Cassini is heavy, but it lands softly
    private const float DockSpeed = .9f;
    private const float DockVibration = .35f;
    private const float DockVibrationDuration = .05f;

    // In metres. The beam comes out of the front of the controller, and the hand is a bit lower
    private static readonly Vector3 GripInHand = new(0, -.035f, .02f);
    /// <summary>The robot has it right above the curl.</summary>
    private const float GripAboveRobotHand = .04f;
    /// <summary>It leans over to the player a bit, in degrees.</summary>
    private const float Lean = 10;

    [SerializeField, Tooltip("What the player points at to take it")]
    private Transform _handle;

    [SerializeField, Tooltip("From the hand to the end. Each of them slides out of the one before it, along Z")]
    private Transform[] _poleParts;

    [SerializeField, Tooltip("For every part that is out")]
    private AudioClip _clickSound;

    [SerializeField]
    private AudioSource _slideSound;

    private Vector3 _place;
    private Quaternion _turn = Quaternion.identity;
    private Vector3 _turnSpeed;
    /// <summary>What the player points at is drawn to this.</summary>
    private Vector3? _goal;
    /// <summary>Where the pole went when it had to stay still.</summary>
    private Vector3 _steadyPole;
    /// <summary>How many parts are out.</summary>
    private float _slid;
    private bool _slidesOut;
    /// <summary>How far the pole has given way, in metres, and how fast that changes.</summary>
    private float _given;
    private float _givenSpeed;
    private float _help;

    /// <summary>The pole is out, and the player holds it.</summary>
    public bool IsOpen => IsInUse && _slid >= SlidingParts;
    public bool IsShut => _slid <= 0;
    /// <summary>Where the player points, in the world. With help this is closer to where it has to be.</summary>
    public Vector3 AimedAt { get; private set; } = Vector3.forward;
    /// <summary>How far the spring in the pole is pushed in, in metres. It swings back a little past zero.</summary>
    public float Given => _given;
    /// <summary>In the world, from the hand to the end of the pole.</summary>
    public Vector3 Direction { get; private set; } = Vector3.forward;
    public Vector3 End => transform.position + Direction * _poleParts[^1].localPosition.z + Direction * PartLength;
    /// <summary>
    /// For the moment in which something falls on the roof. Who follows that with their hand would turn the roof away from it,
    /// because the roof is always lower than where they point.
    /// </summary>
    public bool IsSteady { get; set; }
    /// <summary>From 0 to 1, for a player who doesn't get it in the right place: it goes there more and more by itself.</summary>
    public float Help { get => _help; set => _help = Mathf.Clamp01(value); }

    protected override Transform OfferedPart => _handle;

    private int SlidingParts => _poleParts.Length - 1;

    protected override void Awake()
    {
        base.Awake();
        PlaceParts();
    }

    /// <summary>For a player who leaves with the umbrella in their hand.</summary>
    private void OnDisable()
    {
        PlayerRig.HeldUp = null;
        if (!PlayerRig.HasBeams)
            PlayerRig.ShowBeams(true);
    }

    public void SlideOut(bool isOut)
    {
        if (_slidesOut == isOut)
            return;

        _slidesOut = isOut;
        _slideSound.Play();
    }

    /// <summary>What the player points at is drawn to this, because it is not easy to do that exactly right. Null for none.</summary>
    public void DrawTo(Vector3? direction) => _goal = direction;

    /// <summary>How the pole goes for somebody who points there.</summary>
    public static Vector3 PoleFor(Vector3 aim) => Lift(aim, -BelowAim, LowestAngle);

    /// <summary>Where somebody has to point for a pole that goes there.</summary>
    public static Vector3 AimFor(Vector3 pole) => Lift(pole, BelowAim, LowestAngle + BelowAim);

    /// <summary>Something falls on the roof.</summary>
    public void Hit()
    {
        _givenSpeed += HitSpeed;
        Vibrate(HitVibration, HitVibrationDuration);
    }

    /// <summary>Cassini has come down on the end of the pole.</summary>
    public void Dock()
    {
        AudioSource.PlayOneShot(_clickSound);
        if (!IsInUse)
            return;

        _givenSpeed += DockSpeed;
        Vibrate(DockVibration, DockVibrationDuration);
    }

    // --- In a hand ---

    /// <summary>The player sees the curl from the side, because that is what makes it an umbrella.</summary>
    protected override (Vector3, Quaternion) PoseWithRobot(Vector3 robotHand)
    {
        var place = robotHand + Vector3.up * GripAboveRobotHand;
        var side = Vector3.Cross(Vector3.up, PlayerRig.FlatDirectionTo(place));
        return (place, Quaternion.LookRotation(Quaternion.AngleAxis(-Lean, side) * Vector3.up, side));
    }

    protected override void Leave(Vector3 place, Quaternion turn)
    {
        (_place, _turn) = (place, turn);
        Direction = turn * Vector3.forward;
        _turnSpeed = Vector3.zero;
        IsSteady = false;
    }

    /// <summary>When the headset loses the hand for a moment, it stays where it is.</summary>
    protected override (Vector3, Quaternion) PoseWithPlayer()
    {
        var pointer = Pointer;
        if (pointer != null)
        {
            var origin = pointer.BeamOrigin();
            _place = Vector3.Lerp(_place, origin.position + origin.rotation * GripInHand, Smoothing.Step(FollowSpeed));
        }

        // The curl stays below, however the hand turns
        _turn = Quaternion.LookRotation(Direction, Vector3.up);
        return (_place, _turn);
    }

    protected override void Aim()
    {
        var pointer = Pointer;
        if (pointer == null)
            return;

        AimedAt = DrawnToGoal(Lift(pointer.BeamOrigin().forward, 0, LowestAngle + BelowAim));
        var pole = PoleFor(AimedAt);
        if (IsSteady)
            pole = Vector3.Slerp(_steadyPole, pole, SteadyPart);
        else
            _steadyPole = pole;
        Direction = Vector3.SmoothDamp(Direction, pole, ref _turnSpeed, Slowness).normalized;
    }

    /// <summary>Turns a direction up. The angles are in degrees, and it never gets lower than the lowest one.</summary>
    private static Vector3 Lift(Vector3 direction, float angle, float lowest)
    {
        var ahead = Vector3.ProjectOnPlane(direction, Vector3.up);
        if (ahead.sqrMagnitude < .001f)
            ahead = Vector3.forward;
        var height = Mathf.Atan2(direction.y, ahead.magnitude) * Mathf.Rad2Deg + angle;
        height = Mathf.Clamp(height, lowest, HighestAngle + BelowAim) * Mathf.Deg2Rad;
        return ahead.normalized * Mathf.Cos(height) + Vector3.up * Mathf.Sin(height);
    }

    private Vector3 DrawnToGoal(Vector3 direction)
    {
        if (_goal is not { } goal)
            return direction;

        var near = Mathf.InverseLerp(Mathf.Lerp(PullAngle, PullAngleWithHelp, Help), FullPullAngle, Vector3.Angle(direction, goal));
        return Vector3.Slerp(direction, goal, Mathf.Lerp(Pull, PullWithHelp, Help) * Mathf.SmoothStep(0, 1, near));
    }

    // --- The pole ---

    protected override void Use()
    {
        var before = Mathf.FloorToInt(_slid);
        _slid = Mathf.MoveTowards(_slid, _slidesOut && IsTaken ? SlidingParts : 0, Time.deltaTime * SlidingParts / SlideDuration);
        if (Mathf.FloorToInt(_slid) != before)
            AudioSource.PlayOneShot(_clickSound);

        GiveWay();
        PlaceParts();
        PlayerRig.HeldUp = IsInUse ? (transform.position, End) : null;
        // The pole is there instead of a beam
        if (PlayerRig.HasBeams == IsInUse)
            PlayerRig.ShowBeams(!IsInUse);
    }

    private void GiveWay()
    {
        // In steps the spring can follow, also when a frame takes long
        var step = Mathf.Min(Time.deltaTime, .03f);
        _givenSpeed -= (_given * Stiffness + _givenSpeed * Damping) * step;
        _given = Mathf.Clamp(_given + _givenSpeed * step, -MostGiven / 3, MostGiven);
    }

    private void PlaceParts()
    {
        var place = PoleStart;
        for (var i = 0; i < _poleParts.Length; i++)
        {
            if (i > 0)
                place += Mathf.Max(0, Mathf.Clamp01(_slid - (i - 1)) * PartSlide - Mathf.Max(0, _given) / SlidingParts);
            _poleParts[i].localPosition = Vector3.forward * place;
        }
    }
}
