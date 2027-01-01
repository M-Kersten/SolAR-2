using UnityEngine;

/// <summary>
/// The way of a rocket into the sky, seen from where it stood. It is slow at first, and for a moment it hangs over toward the
/// player. Then it leans away from them, so it doesn't fly over their head, and bends to the side. That is how they see it best:
/// a rocket that only flies away from you is soon a dot. All of it is worked out beforehand, because the sound that the player
/// hears comes from where it was a moment ago.
/// </summary>
public class RocketPath
{
    private const float Step = .04f;
    private const float Duration = 48;

    /// <summary>How much faster it gets in a second, in metres per second. X is the time. A real one never pushes less, but then
    /// the player would see its best part much too small.</summary>
    private static readonly Vector2[] Push =
    {
        new(0, 1.7f), new(3, 1.9f), new(5.5f, 3.4f), new(8, 2.2f), new(15.5f, 1.5f), new(30, 5)
    };

    // It leans over twice: from when to when, and how far from straight up
    private const float FirstLean = 36;
    private const float FirstLeanStart = 4.2f;
    private const float FirstLeanEnd = 12.4f;
    private const float LastLean = 74;
    private const float LastLeanStart = 8.3f;
    private const float LastLeanEnd = 14.6f;

    // And meanwhile it bends to the side. In degrees to the right of straight ahead
    private const float FirstHeading = -15;
    private const float BendStart = 5.9f;
    private const float BendEnd = 9.9f;

    // One engine of the real rocket was late, so it leaned to one side. That was only one degree. This one hangs over to the player
    // and to their left, long enough to be afraid of it
    private const float LateLean = 9;
    private const float LateStart = .8f;
    private const float LateMost = 2.7f;
    private const float LateBack = 3.5f;
    private const float LateEnd = 6.2f;
    private static readonly Vector3 LateAxis = new(-.75f, 0, .66f);

    /// <summary>Above its lowest point. It turns around this place.</summary>
    private const float MiddleHeight = 10;

    private readonly Vector3[] _places;
    private readonly Vector3[] _directions;

    /// <param name="heading">Where it flies to in the end, in degrees to the right of straight ahead</param>
    public RocketPath(float heading)
    {
        var steps = Mathf.CeilToInt(Duration / Step) + 1;
        _places = new Vector3[steps];
        _directions = new Vector3[steps];
        var middle = Vector3.up * MiddleHeight;
        var speed = 0f;
        for (var i = 0; i < steps; i++)
        {
            var time = i * Step;
            _directions[i] = DirectionAt(time, heading);
            _places[i] = middle - _directions[i] * MiddleHeight;
            speed += PushAt(time) * Step;
            middle += _directions[i] * (speed * Step);
        }
    }

    /// <summary>Its lowest point, in metres from where that was.</summary>
    /// <param name="time">In seconds after it left the ground. Before that it stands still</param>
    public Vector3 PlaceAt(float time) => Between(_places, time);

    /// <summary>Which way its nose points.</summary>
    public Vector3 DirectionAt(float time) => Between(_directions, time).normalized;

    private static Vector3 Between(Vector3[] steps, float time)
    {
        var step = Mathf.Clamp(time / Step, 0, steps.Length - 1.001f);
        return Vector3.Lerp(steps[(int)step], steps[(int)step + 1], step % 1);
    }

    private static Vector3 DirectionAt(float time, float heading)
    {
        var lean = FirstLean * Passed(FirstLeanStart, FirstLeanEnd, time)
            + (LastLean - FirstLean) * Passed(LastLeanStart, LastLeanEnd, time);
        heading = Mathf.Lerp(FirstHeading, heading, Passed(BendStart, BendEnd, time));
        var late = LateLean * Passed(LateStart, LateMost, time) * (1 - Passed(LateBack, LateEnd, time));
        return Quaternion.AngleAxis(late, LateAxis) * (Quaternion.Euler(lean, heading, 0) * Vector3.up);
    }

    private static float PushAt(float time)
    {
        for (var i = 1; i < Push.Length; i++)
        {
            if (time < Push[i].x)
                return Mathf.Lerp(Push[i - 1].y, Push[i].y, Mathf.InverseLerp(Push[i - 1].x, Push[i].x, time));
        }

        return Push[^1].y;
    }

    private static float Passed(float start, float end, float time) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(start, end, time));
}
