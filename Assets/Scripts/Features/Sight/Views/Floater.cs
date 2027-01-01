using UnityEngine;

/// <summary>
/// Something that hangs loose in the air, because the whole deck falls and it falls along. A hand can push it away. After that it
/// slowly comes back to where the player can reach it.
/// </summary>
public class Floater
{
    // To its goal: per second squared and per second
    private const float Pull = 1.1f;
    private const float Drag = .85f;
    /// <summary>In metres per second. Faster would only make it leave.</summary>
    private const float Fastest = .8f;

    // Of a hand that pushes, in metres: how thick it is, and how far it goes on from its hollow to the fingers
    private const float HandRadius = .038f;
    private const float HandLength = .085f;
    /// <summary>In metres per second: it leaves a hand a little faster than that hand goes, so also one that keeps still.</summary>
    private const float SmallPush = .06f;

    /// <summary>In metres, from the eyes. Closer by it is not nice to look at.</summary>
    private const float Nearest = .42f;

    private readonly float _radius;

    public Floater(float radius) => _radius = radius;

    public Vector3 Position { get; private set; }
    /// <summary>In metres per second.</summary>
    public Vector3 Speed { get; private set; }

    public void Put(Vector3 position, Vector3 speed) => (Position, Speed) = (position, speed);

    /// <summary>For every frame.</summary>
    /// <param name="goal">Where it slowly goes, in the world</param>
    public void Move(Vector3 goal, Vector3 eyes)
    {
        Speed += (goal - Position) * (Pull * Time.deltaTime);
        Speed *= Mathf.Exp(-Drag * Time.deltaTime);
        Speed = Vector3.ClampMagnitude(Speed, Fastest);
        Position += Speed * Time.deltaTime;

        var fromEyes = Position - eyes;
        if (fromEyes.magnitude < Nearest + _radius)
            Position = eyes + fromEyes.normalized * (Nearest + _radius);
    }

    /// <summary>When a hand touches it, it gets the speed of that hand.</summary>
    /// <returns>How hard the hand pushed, in metres per second. 0 without a hand</returns>
    public float TryPush(HandMotion hand)
    {
        if (!hand.IsSeen)
            return 0;

        var fingers = hand.Palm.rotation * Vector3.forward;
        var along = Mathf.Clamp(Vector3.Dot(Position - hand.Palm.position, fingers), 0, HandLength);
        var touched = hand.Palm.position + fingers * along;
        var outward = Position - touched;
        if (outward.magnitude > HandRadius + _radius)
            return 0;

        outward = outward.sqrMagnitude > 0 ? outward.normalized : Vector3.up;
        Position = touched + outward * (HandRadius + _radius);
        var push = Vector3.Dot(hand.Velocity - Speed, outward) + SmallPush;
        // It is already on its way
        if (push <= 0)
            return 0;

        Speed += outward * push;
        return push;
    }

    /// <summary>Two balls never go through each other.</summary>
    public void TryBounce(Floater other)
    {
        var between = Position - other.Position;
        var tooClose = _radius + other._radius - between.magnitude;
        if (tooClose <= 0 || between.sqrMagnitude == 0)
            return;

        var way = between.normalized;
        Position += way * (tooClose / 2);
        other.Position -= way * (tooClose / 2);
        var closing = Vector3.Dot(other.Speed - Speed, way);
        if (closing <= 0)
            return;

        Speed += way * closing;
        other.Speed -= way * closing;
    }
}
