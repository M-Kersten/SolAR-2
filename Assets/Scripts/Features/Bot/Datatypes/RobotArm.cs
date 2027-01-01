using UnityEngine;

/// <summary>
/// An arm of the robot that does something else than the animation: it holds something, points at something, or is held out
/// to the player. It swings there, a bit too far, and back again.
/// </summary>
public class RobotArm
{
    private const float LongestStep = .05f;
    /// <summary>Closer to the animation than this, nobody sees the difference.</summary>
    private const float Nothing = .002f;
    /// <summary>From one goal to the next.</summary>
    private const float TurnSpeed = 9;
    // The middle of the hand on the bone of the left arm. The right one is mirrored
    private static readonly Vector3 HandOnArm = new(-.0004f, .0027f, .0006f);

    private readonly Transform _bone;
    private readonly Vector3 _mirror;
    /// <summary>From 0 to 1 in X: how much it does this, and not what the animation does.</summary>
    private readonly Spring _reach = new(12, .66f);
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

    /// <summary>It is there at once, or it starts from what the animation does.</summary>
    public void Jump(bool isThere) => _reach.Jump(isThere ? Vector3.right : Vector3.zero);

    /// <summary>For a direction that is made for the left arm.</summary>
    public Vector3 Mirror(Vector3 direction) => Vector3.Scale(direction, _mirror);

    /// <summary>After the Animator.</summary>
    /// <param name="goal">Null when the animation can have the arm. On the way back it keeps its goal, or it would jump</param>
    public void Move(ArmGoal? goal)
    {
        if (goal is { } next)
            _goal = _reach.Value.x < Nothing ? next : ArmGoal.Lerp(_goal, next, Smoothing.Step(TurnSpeed));

        var much = _reach.Move(goal != null ? Vector3.right : Vector3.zero, Mathf.Min(Time.deltaTime, LongestStep)).x;
        _bone.localScale = Vector3.one * Mathf.LerpUnclamped(1, _goal.Size, much);
        if (goal == null && Mathf.Abs(much) < Nothing)
            return;

        var turn = Quaternion.AngleAxis(_goal.Roll * _mirror.x, _goal.Direction) * Quaternion.FromToRotation(_bone.up, _goal.Direction);
        _bone.rotation = Quaternion.SlerpUnclamped(Quaternion.identity, turn, much) * _bone.rotation;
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
