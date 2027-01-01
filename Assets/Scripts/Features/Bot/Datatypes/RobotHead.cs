using UnityEngine;

/// <summary>
/// The head of the robot. It looks at what it is about before the body turns, and stays level when the body leans. What the
/// head does in a clip, like nodding, comes on top of that.
/// </summary>
public class RobotHead
{
    /// <summary>In degrees. It has a scarf around its neck.</summary>
    private const float MostTurn = 38;
    private const float LongestStep = .05f;

    private readonly Transform _robot;
    private readonly Transform _body;
    private readonly Transform _head;
    /// <summary>From the body as it is in the skeleton to the robot.</summary>
    private readonly Quaternion _robotFromBody;
    private readonly Spring _turn = new(15, .75f);
    /// <summary>To its side, in degrees.</summary>
    private readonly Spring _tilt = new(6, .6f);
    private float _tilted;
    private float _endOfTilt;

    /// <summary>Before the first clip plays.</summary>
    public RobotHead(Transform robot, Transform body, Transform head)
    {
        _robot = robot;
        _body = body;
        _head = head;
        _robotFromBody = Quaternion.Inverse(body.rotation) * robot.rotation;
    }

    /// <summary>It holds its head aside, like somebody who is curious or glad.</summary>
    /// <param name="angle">In degrees</param>
    /// <param name="duration">In seconds. For 0 it has to be said again in every frame</param>
    public void Tilt(float angle, float duration)
    {
        if (Time.time < _endOfTilt && duration <= 0)
            return;

        _tilted = angle;
        _endOfTilt = Time.time + duration;
    }

    /// <summary>After the Animator.</summary>
    /// <param name="nod">Down, in degrees. It comes on top, right away</param>
    /// <returns>How far it still has to turn, in degrees to its own left and up. The eyes are there already</returns>
    public Vector2 LookAt(Vector3 sight, float nod)
    {
        var toSight = sight - _head.position;
        var way = Quaternion.Inverse(_robot.rotation) * Quaternion.LookRotation(toSight);
        way.ToAngleAxis(out var angle, out var axis);
        if (angle > 180)
            angle -= 360;

        var step = Mathf.Min(Time.deltaTime, LongestStep);
        _turn.Move(axis * Mathf.Clamp(angle, -MostTurn, MostTurn), step);
        var tilt = _tilt.Move(Vector3.forward * (Time.time <= _endOfTilt ? _tilted : 0), step).z;
        var turn = Quaternion.AngleAxis(_turn.Value.magnitude, _turn.Value);

        // In a flip the body goes around, and the head goes along with it
        var body = _body.rotation * _robotFromBody;
        _head.rotation = body * turn * Quaternion.Euler(nod, 0, tilt) * Quaternion.Inverse(body) * _head.rotation;

        var left = Quaternion.Inverse(_robot.rotation * turn) * toSight;
        return new Vector2(-Mathf.Atan2(left.x, left.z), Mathf.Atan2(left.y, new Vector2(left.x, left.z).magnitude)) * Mathf.Rad2Deg;
    }
}
