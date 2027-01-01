using UnityEngine;

/// <summary>
/// How the robot hangs and flies in the air. It has weight: it leaves slowly, leans towards where it goes, drifts a bit too
/// far and comes back. It turns its head first and its body after that, so the player sees it from all sides.
/// </summary>
public class RobotFlight
{
    // In degrees: for every metre per second, and for every metre per second that it gets faster in a second
    private const float LeanOfSpeed = 1.5f;
    private const float LeanOfPush = 2.4f;
    private const float MostLean = 15;
    /// <summary>It turns a bit to where it flies: in degrees for every metre per second to its side.</summary>
    private const float TurnOfSpeed = 24;
    private const float MostTurn = 34;
    /// <summary>In a turn it leans inwards, like somebody on a bike.</summary>
    private const float LeanOfTurn = .035f;
    /// <summary>The body lets the head do this much, in degrees, before it turns too.</summary>
    private const float Patience = 9;
    /// <summary>The part of looking up and down that the body does.</summary>
    private const float ShareOfBody = .4f;
    /// <summary>In metres per second. More than this is no flight but another place.</summary>
    private const float Fastest = 5;
    private const float LongestStep = .05f;
    private const float FastestTake = 2;
    /// <summary>In seconds. In this time its arm swings to what it takes.</summary>
    private const float ArmSwing = .4f;
    // With this speed, or when it is pushed this hard, its flame is as large as it gets. In metres and seconds
    private const float FastFlight = 1.6f;
    private const float HardPush = 9;

    private readonly Spring _place = new(4.8f, .74f);
    /// <summary>
    /// What is left of the way to something that it holds. Not faster, because it can be on the other side of a poster that also
    /// moves: together that goes too fast this close to the player.
    /// </summary>
    private readonly Spring _way = new(5.5f, .8f);
    /// <summary>Follows the speed of the robot, so its own speed is how hard the robot is pushed.</summary>
    private readonly Spring _push = new(20, .95f);
    private readonly Spring _lean = new(13, .6f);
    /// <summary>Up and down in X, and around in Y. In degrees.</summary>
    private readonly Spring _turn = new(6.5f, .8f);

    private Vector3 _last;
    /// <summary>From its middle to its hand, and how long it has been holding that.</summary>
    private Vector3 _arm;
    private float _held;
    private float _heading;
    private float _stillness;

    /// <summary>Leaning and all.</summary>
    public Quaternion Turn { get; private set; } = Quaternion.identity;

    /// <summary>In metres per second.</summary>
    public Vector3 Speed => _push.Value;

    /// <summary>From 0 to 1: how hard it works to get where it goes.</summary>
    public float Effort => Mathf.Clamp01(Mathf.Max(_push.Value.magnitude / FastFlight, _push.Speed.magnitude / HardPush));

    /// <summary>It is there at once, and looks at something.</summary>
    public void Jump(Vector3 place, Vector3 sight)
    {
        _place.Jump(place);
        _last = place;
        _push.Jump(Vector3.zero);
        _lean.Jump(Vector3.zero);
        var angles = AnglesTo(sight - place);
        _heading = angles.y;
        _turn.Jump(new Vector3(angles.x * ShareOfBody, angles.y));
        Turn = Quaternion.Euler(_turn.Value);
    }

    /// <summary>To its place in the air. That can move too.</summary>
    /// <param name="isStill">It holds its breath, for example for a photo</param>
    public Vector3 FlyTo(Vector3 goal, bool isStill)
    {
        _stillness = Mathf.MoveTowards(_stillness, isStill ? 1 : 0, Time.deltaTime);
        return _place.Move(goal, Step) + Hover() * (1 - _stillness);
    }

    /// <summary>A small jump on the spot, for joy.</summary>
    /// <param name="speed">In metres per second</param>
    public void Hop(float speed) => _place.Push(Vector3.up * speed);

    /// <summary>It takes something in its hand, from where it is now.</summary>
    /// <param name="hand">Where the robot is when its hand is on it</param>
    public void Take(Vector3 place, Vector3 hand)
    {
        _way.Jump(place - hand);
        // It may still be on its way with something else, and then it does not stop dead
        _way.Push(Vector3.ClampMagnitude(_push.Value, FastestTake));
        _held = 0;
    }

    /// <summary>Along with what it holds. After the first moment its hand never comes off it.</summary>
    /// <param name="hand">Where the robot is when its hand is on it</param>
    /// <param name="arm">From the middle of the robot to its hand</param>
    public Vector3 FlyWith(Vector3 hand, Vector3 arm)
    {
        // An arm that swings doesn't throw the robot aside: it is only a bit closer to what it takes, or further away
        if (_held > 0 && _held < ArmSwing)
            _way.Shift(arm - _arm);
        _arm = arm;
        _held += Time.deltaTime;

        var place = hand + _way.Move(Vector3.zero, Step);
        // When it lets go, it flies on from here
        _place.Jump(place);
        _place.Push(_push.Value);
        return place;
    }

    /// <summary>For every frame, when the robot is where it will be. The lean is for the next frame.</summary>
    /// <param name="sight">What it looks at</param>
    public void Lean(Vector3 place, Vector3 sight)
    {
        var speed = Vector3.ClampMagnitude((place - _last) / Mathf.Max(Time.deltaTime, 1e-4f), Fastest);
        _last = place;
        _push.Move(speed, Step);

        // The body waits until the head has to turn far, and then it comes all the way
        var angles = AnglesTo(sight - place);
        var aside = Vector3.Dot(_push.Value, Quaternion.Euler(0, angles.y, 0) * Vector3.right);
        var heading = angles.y + Mathf.Clamp(aside * TurnOfSpeed, -MostTurn, MostTurn);
        if (Mathf.Abs(Mathf.DeltaAngle(_heading, heading)) > Patience)
            _heading = heading;
        var goal = new Vector3(angles.x * ShareOfBody, _turn.Value.y + Mathf.DeltaAngle(_turn.Value.y, _heading));
        _turn.Move(goal, Step);

        var flat = Vector3.ProjectOnPlane(_push.Value * LeanOfSpeed + _push.Speed * LeanOfPush, Vector3.up);
        _lean.Move(Vector3.ClampMagnitude(Vector3.Cross(Vector3.up, flat), MostLean), Step);
        var leaning = Quaternion.AngleAxis(_lean.Value.magnitude, _lean.Value);
        Turn = leaning * Quaternion.Euler(_turn.Value.x, _turn.Value.y, -_turn.Speed.y * LeanOfTurn);
    }

    private static float Step => Mathf.Min(Time.deltaTime, LongestStep);

    /// <summary>Never twice the same, because the three waves don't fit together. In metres</summary>
    private static Vector3 Hover()
    {
        var time = Time.time;
        return new Vector3(
            .007f * Mathf.Sin(time * .83f) + .004f * Mathf.Sin(time * 1.9f),
            .011f * Mathf.Sin(time * 1.31f) + .005f * Mathf.Sin(time * 2.7f + 1),
            .006f * Mathf.Sin(time * .67f + 2));
    }

    /// <summary>How far to look down and around, in degrees.</summary>
    private static Vector3 AnglesTo(Vector3 direction)
    {
        var flat = new Vector2(direction.x, direction.z).magnitude;
        return new Vector3(-Mathf.Atan2(direction.y, flat), Mathf.Atan2(direction.x, direction.z)) * Mathf.Rad2Deg;
    }
}
