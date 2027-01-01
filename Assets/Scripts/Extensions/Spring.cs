using UnityEngine;

/// <summary>
/// Something that goes to its goal like a weight on a spring: it leaves slowly, goes a little too far and comes back.
/// When the goal changes halfway it doesn't start again, but bends off.
/// </summary>
public class Spring
{
    // At exactly 1 the formula would divide by zero
    private const float MostDamping = .999f;

    /// <summary>How fast a swing dies out, and how fast it swings, both per second.</summary>
    private readonly float _damping;
    private readonly float _frequency;

    /// <param name="speed">How fast it goes. With 5 it is there after about .6 seconds, with 10 in half of that</param>
    /// <param name="damping">At 1 it stops at its goal. At .7 it goes past it by a twentieth of the way, at .4 by a quarter</param>
    public Spring(float speed, float damping)
    {
        damping = Mathf.Min(damping, MostDamping);
        _damping = speed * damping;
        _frequency = speed * Mathf.Sqrt(1 - damping * damping);
    }

    public Vector3 Value { get; private set; }

    /// <summary>Per second.</summary>
    public Vector3 Speed { get; private set; }

    /// <summary>It is there at once, and hangs still.</summary>
    public void Jump(Vector3 value)
    {
        Value = value;
        Speed = Vector3.zero;
    }

    /// <summary>It goes along with something, and keeps its speed.</summary>
    public void Shift(Vector3 offset) => Value += offset;

    /// <summary>A knock against it, on top of the speed that it already has.</summary>
    public void Push(Vector3 speed) => Speed += speed;

    /// <summary>
    /// Where a damped spring really is after this time. Adding up speeds is simpler, but in slow frames a stiff spring then
    /// shoots further past its goal every time, until the numbers are too large to use.
    /// </summary>
    /// <param name="time">Since the last time, in seconds</param>
    public Vector3 Move(Vector3 goal, float time)
    {
        var fade = Mathf.Exp(-_damping * time);
        var sine = Mathf.Sin(_frequency * time) / _frequency;
        var cosine = Mathf.Cos(_frequency * time);
        var offset = Value - goal;
        var push = Speed + offset * _damping;
        Value = goal + fade * (offset * cosine + push * sine);
        Speed = fade * (Speed * cosine - (push * _damping + offset * (_frequency * _frequency)) * sine);
        return Value;
    }
}
