using UnityEngine;

/// <summary>
/// Something that hangs. It gives way to a push, stays behind when its hook moves away, and settles. It has a real length, so a long
/// thing swings slower than a short one. Only one Swing may turn an object, and nothing else.
/// </summary>
public class Swing
{
    private const float Gravity = 9.81f;
    /// <summary>How much it feels of what its hook does. With all of it, a box would swing up to its rod in the hand of the robot.</summary>
    private const float Drag = .25f;
    /// <summary>In metres per second, per second. This much makes it hang at 10 degrees.</summary>
    private const float MostDrag = 1.8f;
    /// <summary>Per second. A hook moves in steps of a frame, and without this what hangs on it would tremble.</summary>
    private const float Smoothness = 20;
    private const float LongestStep = .05f;

    private readonly Spring _spring;
    private Vector3 _hook;
    private Vector3 _hookSpeed;
    /// <summary>What it feels of its hook, as seen from the thing that hangs.</summary>
    private Vector3 _pull;
    private bool _hasHook;

    /// <param name="length">From the hook to the middle of what hangs, in metres</param>
    /// <param name="damping">Per second. 5 settles in about a second</param>
    public Swing(float length, float damping)
    {
        var speed = Mathf.Sqrt(Gravity / length);
        _spring = new Spring(speed, damping / (2 * speed));
    }

    /// <summary>In degrees. The end of the thing goes to the player, who is on the side of -Z, and to +X.</summary>
    public (float ToPlayer, float Sideways) Angle => (_spring.Value.x, _spring.Value.y);
    public Quaternion Turn => Quaternion.AngleAxis(_spring.Value.y, Vector3.forward) * Quaternion.AngleAxis(_spring.Value.x, Vector3.right);

    /// <summary>In degrees per second.</summary>
    public void Push(float toPlayer, float sideways = 0) => _spring.Push(new Vector3(toPlayer, sideways));

    /// <summary>It hangs still, and its hook can be somewhere else: the player has gone to another place.</summary>
    public void Rest()
    {
        _spring.Jump(Vector3.zero);
        _pull = _hookSpeed = Vector3.zero;
        _hasHook = false;
    }

    /// <summary>Call it once a frame, after the hook has moved. Returns how the thing is turned from how it hangs still.</summary>
    /// <param name="hook">In the world</param>
    /// <param name="rest">How the thing is turned in the world when it hangs still</param>
    public Quaternion Move(Vector3 hook, Quaternion rest, float time)
    {
        if (time <= 0)
            return Turn;

        var speed = _hasHook ? (hook - _hook) / time : Vector3.zero;
        var change = _hasHook ? (speed - _hookSpeed) / time : Vector3.zero;
        (_hook, _hookSpeed, _hasHook) = (hook, speed, true);

        var felt = Quaternion.Inverse(rest) * change * Drag;
        felt *= MostDrag / (MostDrag + felt.magnitude);
        _pull = Vector3.Lerp(_pull, felt, 1 - Mathf.Exp(-Smoothness * time));

        // Under a steady pull it would hang still at this angle
        var goal = new Vector3(_pull.z, -_pull.x) * (Mathf.Rad2Deg / Gravity);
        _spring.Move(goal, Mathf.Min(time, LongestStep));
        return Turn;
    }
}
