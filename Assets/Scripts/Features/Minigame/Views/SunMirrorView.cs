using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The travel mirror of the robot. In the hand of the player it catches the light of the sun and throws that where the hand
/// points. For that it turns in its fork by itself, so the player doesn't have to think about how a mirror works.
/// Moves after the robot, and before the circle around what the robot gives.
/// </summary>
[DefaultExecutionOrder(-5)]
public class SunMirrorView : BackpackThingView
{
    private const float FollowSpeed = 24;
    /// <summary>A hand is never quite still, and far away that shows.</summary>
    private const float AimSpeed = 13;
    private const float LightDuration = .5f;

    // In metres. The beam comes out of the front of the controller, and the hand is a bit lower
    private static readonly Vector3 GripInHand = new(0, -.035f, .02f);
    /// <summary>The robot has it by the lower half of the grip.</summary>
    private const float GripAboveRobotHand = .035f;
    private const float LightReach = 10;

    // Between the sun and where the light goes, in degrees. No mirror can throw light straight away from the sun
    private const float WeakLightAngle = 140;
    private const float NoLightAngle = 165;

    // The light is drawn to what the player looks for, when it comes this close. In degrees. With help it starts further away,
    // and goes all the way
    private const float PullAngle = 5;
    private const float PullAngleWithHelp = 20;
    private const float FullPullAngle = 1.5f;
    private const float Pull = .6f;
    private const float PullWithHelp = 1;
    /// <summary>In between two of them, a hand that is not still would make the light go back and forth.</summary>
    private const float KeepGoalAngle = 1.5f;

    private const float FoundVibration = .6f;
    private const float FoundVibrationDuration = .09f;

    private static readonly int MirrorPlace = Shader.PropertyToID("_MirrorPlace");
    private static readonly int MirrorBeam = Shader.PropertyToID("_MirrorBeam");
    private static readonly int ToSun = Shader.PropertyToID("_ToSun");
    private static readonly int PainterTurn = Shader.PropertyToID("_PainterTurn");

    [SerializeField, Tooltip("Swings in the fork. The glass is on the side of Z")]
    private Transform _disc;

    [SerializeField]
    private Renderer _glass;

    [SerializeField]
    private Light _sun;

    [SerializeField, Tooltip("What the glass shows was painted from here")]
    private Transform _painting;

    [SerializeField]
    private AudioClip _lightSound;

    private MaterialPropertyBlock _look;
    private IReadOnlyList<Transform> _goals = Array.Empty<Transform>();
    /// <summary>The one that the light is drawn to.</summary>
    private Transform _goal;
    /// <summary>The place of the grip, a bit calmer than the hand.</summary>
    private Vector3 _place;
    private Quaternion _turn;
    /// <summary>Of the light, from 0 to 1.</summary>
    private float _strength;

    /// <summary>It throws light now.</summary>
    public bool IsShining => _strength > .5f;
    /// <summary>In the world.</summary>
    public Vector3 Beam { get; private set; } = Vector3.forward;
    /// <summary>Somewhere in the light. How far away doesn't matter to who looks at it.</summary>
    public Vector3 LightPlace => _disc.position + Beam * LightReach;
    /// <summary>From 0 to 1, for a player who can't find anything: the light goes there more and more by itself.</summary>
    public float Help { get; set; }

    protected override Transform OfferedPart => _disc;

    private Vector3 DirectionToSun => -_sun.transform.forward;

    protected override void Awake()
    {
        base.Awake();
        _look = new MaterialPropertyBlock();
    }

    /// <summary>The player leaves this place.</summary>
    private void OnDisable()
    {
        _strength = 0;
        ShowLight();
    }

    /// <summary>The light is drawn to these, because a hand is never quite still.</summary>
    public void DrawTo(IReadOnlyList<Transform> goals) => _goals = goals;

    /// <summary>From the middle of the light, in degrees.</summary>
    public float AngleTo(Vector3 place) => Vector3.Angle(Beam, place - _disc.position);

    /// <summary>The middle of the light, as far away as this place.</summary>
    public Vector3 LightBeside(Vector3 place) => _disc.position + Beam * Vector3.Distance(place, _disc.position);

    /// <summary>The player feels that they found something.</summary>
    public void Vibrate() => Vibrate(FoundVibration, FoundVibrationDuration);

    protected override void Use()
    {
        TurnDisc();
        var wasShining = IsShining;
        _strength = Mathf.MoveTowards(_strength, IsInUse ? 1 : 0, Time.deltaTime / LightDuration);
        if (IsShining && !wasShining)
            AudioSource.PlayOneShot(_lightSound);
        ShowLight();
    }

    // --- In a hand ---

    protected override (Vector3, Quaternion) PoseWithRobot(Vector3 robotHand)
    {
        var place = robotHand + Vector3.up * GripAboveRobotHand;
        return (place, Quaternion.LookRotation(-PlayerRig.FlatDirectionTo(place)));
    }

    protected override void Leave(Vector3 place, Quaternion turn) => (_place, _turn) = (place, turn);

    /// <summary>
    /// The grip stays upright, and turns so that the disc only has to nod. When the headset loses the hand for a moment, it
    /// stays where it is.
    /// </summary>
    protected override (Vector3, Quaternion) PoseWithPlayer()
    {
        var pointer = Pointer;
        if (pointer != null)
        {
            var origin = pointer.BeamOrigin();
            _place = Vector3.Lerp(_place, origin.position + origin.rotation * GripInHand, Smoothing.Step(FollowSpeed));
        }

        var ahead = Vector3.ProjectOnPlane(GlassDirection, Vector3.up);
        if (ahead.sqrMagnitude > .01f)
            _turn = Quaternion.Slerp(_turn, Quaternion.LookRotation(ahead), Smoothing.Step(FollowSpeed));
        return (_place, _turn);
    }

    /// <summary>With the robot the player looks into it, and in their own hand it catches the sun.</summary>
    private void TurnDisc()
    {
        var goal = IsTaken ? GlassDirection : PlayerRig.Camera.transform.position - _disc.position;
        _disc.rotation = Quaternion.Slerp(_disc.rotation, Quaternion.LookRotation(goal), Smoothing.Step(FollowSpeed));
    }

    /// <summary>Halfway between the sun and where the light goes: that is how a mirror works.</summary>
    private Vector3 GlassDirection => (DirectionToSun + Beam).normalized;

    // --- Light ---

    protected override void Aim()
    {
        var pointer = Pointer;
        if (pointer != null)
            Beam = Vector3.Slerp(Beam, DrawnToGoal(pointer.BeamOrigin().forward), Smoothing.Step(AimSpeed)).normalized;
    }

    private Vector3 DrawnToGoal(Vector3 direction)
    {
        if (_goals.Count == 0)
            return direction;

        // By hand and not with a query, because this happens in every frame and must leave nothing to clean up
        var last = _goal;
        var smallest = float.PositiveInfinity;
        for (var i = 0; i < _goals.Count; i++)
        {
            var angle = AngleOf(_goals[i]) - (_goals[i] == last ? KeepGoalAngle : 0);
            if (angle < smallest)
                (_goal, smallest) = (_goals[i], angle);
        }

        var near = Mathf.InverseLerp(Mathf.Lerp(PullAngle, PullAngleWithHelp, Help), FullPullAngle, AngleOf(_goal));
        var pull = Mathf.Lerp(Pull, PullWithHelp, Help) * Mathf.SmoothStep(0, 1, near);
        return Vector3.Slerp(direction, (_goal.position - _disc.position).normalized, pull);

        float AngleOf(Transform goal) => Vector3.Angle(direction, goal.position - _disc.position);
    }

    /// <summary>The painted land gets the light in its own shader, just like who stands in it.</summary>
    private void ShowLight()
    {
        var power = _strength * Mathf.InverseLerp(NoLightAngle, WeakLightAngle, Vector3.Angle(DirectionToSun, Beam));
        Vector4 place = _disc.position;
        place.w = power;
        Shader.SetGlobalVector(MirrorPlace, place);
        Shader.SetGlobalVector(MirrorBeam, Beam);

        var turn = _painting.eulerAngles.y * Mathf.Deg2Rad;
        _look.SetVector(ToSun, DirectionToSun);
        _look.SetVector(PainterTurn, new Vector4(Mathf.Cos(turn), Mathf.Sin(turn)));
        _glass.SetPropertyBlock(_look);
    }
}
