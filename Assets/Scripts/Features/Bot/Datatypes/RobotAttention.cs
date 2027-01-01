using UnityEngine;

/// <summary>
/// What the robot looks at with its eyes and its head, while its body stays turned to the player: the hand that comes for its own, what it
/// points at, and who talks. In between it always looks back at the player, because it is about them.
/// </summary>
public class RobotAttention
{
    // In seconds
    private static readonly Vector2 LookAway = new(1.2f, 2.4f);
    private static readonly Vector2 LookBack = new(.9f, 1.7f);
    // When it has asked something, it only glances at what that is about, and waits for the player
    private static readonly Vector2 GlanceAway = new(.7f, 1.2f);
    private static readonly Vector2 WaitForAnswer = new(2.2f, 3.8f);

    private Vector3? _last;
    private bool _isAway;
    private float _end;

    /// <param name="hand">Of the player, on the way to the hand of the robot. Null when there is none</param>
    /// <param name="other">What it points at, or who talks. Null when it is only about the player</param>
    /// <param name="isAsking">It waits for an answer</param>
    public Vector3 Choose(Vector3 player, Vector3? hand, Vector3? other, bool isAsking)
    {
        var isNew = other != null && _last == null;
        _last = other;
        if (hand != null)
            return hand.Value;
        if (other == null)
            return player;

        if (isNew || Time.time > _end)
        {
            _isAway = isNew || !_isAway;
            var time = isAsking ? _isAway ? GlanceAway : WaitForAnswer : _isAway ? LookAway : LookBack;
            _end = Time.time + Random.Range(time.x, time.y);
        }

        return _isAway ? other.Value : player;
    }
}
