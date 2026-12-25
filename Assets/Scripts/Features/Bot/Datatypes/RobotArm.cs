using UnityEngine;

/// <summary>
/// An arm of the robot that does something else than the animation: it holds something, points at something, or is held out
/// to the player. It goes there smoothly, and back again.
/// </summary>
public class RobotArm
{
    private const float Duration = .35f;
    /// <summary>From one goal to the next.</summary>
    private const float TurnSpeed = 9;
    // The middle of the hand on the bone of the left arm. The right one is mirrored
    private static readonly Vector3 HandOnArm = new(-.0004f, .0027f, .0006f);

    private readonly Transform _bone;
    private readonly Vector3 _mirror;
    private ArmGoal _goal = new(Vector3.up);

    public RobotArm(Transform bone, BotHand side)
    {
        _bone = bone;
        Side = side;
        _mirror = new Vector3(side == BotHand.Left ? 1 : -1, 1, 1);
    }

    public BotHand Side { get; }
    public Vector3 Shoulder => _bone.position;
    public Vector3 Hand => _bone.TransformPoint(Mirror(HandOnArm));

    /// <summary>From 0 to 1: how much it does this, and not what the animation does.</summary>
    public float Reach { get; set; }

    /// <summary>For a direction that is made for the left arm.</summary>
    public Vector3 Mirror(Vector3 direction) => Vector3.Scale(direction, _mirror);

    /// <summary>After the Animator.</summary>
    /// <param name="goal">Null when the animation can have the arm. On the way back it keeps its goal, or it would jump</param>
    public void Move(ArmGoal? goal)
    {
        if (goal is { } next)
            _goal = Reach == 0 ? next : ArmGoal.Lerp(_goal, next, Smoothing.Step(TurnSpeed));
        Reach = Mathf.MoveTowards(Reach, goal != null ? 1 : 0, Time.deltaTime / Duration);

        var much = Mathf.SmoothStep(0, 1, Reach);
        _bone.localScale = Vector3.one * Mathf.Lerp(1, _goal.Size, much);
        if (much == 0)
            return;

        var turn = Quaternion.AngleAxis(_goal.Roll * _mirror.x, _goal.Direction) * Quaternion.FromToRotation(_bone.up, _goal.Direction);
        _bone.rotation = Quaternion.Slerp(Quaternion.identity, turn, much) * _bone.rotation;
    }
}

/// <summary>Where an arm has to go.</summary>
public readonly struct ArmGoal
{
    /// <summary>In the world.</summary>
    public readonly Vector3 Direction;
    /// <summary>In degrees around that direction, for the left arm. At 90 the palm is up.</summary>
    public readonly float Roll;
    public readonly float Size;

    public ArmGoal(Vector3 direction, float roll = 0, float size = 1)
    {
        Direction = direction.normalized;
        Roll = roll;
        Size = size;
    }

    public static ArmGoal Lerp(ArmGoal from, ArmGoal to, float step) => new(
        Vector3.Slerp(from.Direction, to.Direction, step),
        Mathf.Lerp(from.Roll, to.Roll, step),
        Mathf.Lerp(from.Size, to.Size, step));
}
