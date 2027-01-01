using UnityEngine;

/// <summary>
/// A bone that turns and moves in the directions of the character, whatever way the bone itself points. A spring drives it,
/// so nothing starts or stops at once. And no two parts move in step: what hangs on another part follows a bit later.
/// </summary>
public class CharacterJoint
{
    private const float SwayFade = 5;
    /// <summary>How much later in a swing every next part is, from the body to the hands. A whole swing is 6.3</summary>
    private const float Delay = .42f;
    // One swing is larger than the next, and that has a rhythm of its own
    private const float Unevenness = .22f;
    private const float UnevenSpeed = .37f;
    /// <summary>
    /// Before it goes to another pose it moves back first, like somebody who is about to jump. As a part of its own speed
    /// </summary>
    private const float RunUp = .45f;
    /// <summary>For less than this it needs no run-up. In degrees</summary>
    private const float SmallTurn = 6;
    /// <summary>Below this a part hangs loose, like a hat or an antenna.</summary>
    private const float LooseDamping = .61f;
    // In degrees per second, when something hits it. What hangs loose gets this for its own speed, because a slow part swings further
    private const float BodyKnock = 35;
    private const float LooseKnock = -12;
    private const float MostKnock = 120;

    private readonly Transform _character;
    private readonly Transform _bone;
    private readonly Quaternion _parentAtRest;
    private readonly Quaternion _atRest;
    private readonly Vector3 _placeAtRest;
    private readonly float _parentSize;
    private readonly float _speed;
    private readonly float _delay;
    private readonly bool _isLoose;
    private readonly Spring _angles;
    private readonly Spring _move;
    /// <summary>For something that only goes up and down. Null when it turns every way.</summary>
    private readonly Vector3? _hinge;

    private PartPose _goal;
    /// <summary>Where it goes when it is its turn, and in how many seconds that is. Null when it is already on its way.</summary>
    private PartPose? _next;
    private float _wait;
    private bool _hasRunUp;
    private Vector3 _sway;
    private Vector3 _swayMove;

    /// <param name="depth">How many parts there are between this one and the body</param>
    public CharacterJoint(Transform character, Transform bone, Vector2 spring, float? heading, int depth)
    {
        Name = bone.name;
        Depth = depth;
        _speed = spring.x;
        _delay = depth * Delay;
        _isLoose = spring.y < LooseDamping;
        _character = character;
        _bone = bone;
        _angles = new Spring(spring.x, spring.y);
        _move = new Spring(spring.x, spring.y);
        _parentAtRest = Quaternion.Inverse(character.rotation) * bone.parent.rotation;
        _atRest = Quaternion.Inverse(character.rotation) * bone.rotation;
        _placeAtRest = bone.localPosition;
        _parentSize = bone.parent.lossyScale.x / character.lossyScale.x;
        if (heading != null)
            _hinge = Vector3.Cross(Vector3.up, Quaternion.AngleAxis(-heading.Value, Vector3.up) * Vector3.forward);
    }

    /// <summary>Asked for in every frame, and Unity makes a new text of it every time.</summary>
    public string Name { get; }

    /// <summary>What the mood asks. The view can add something to its angles, to look at the player.</summary>
    public Vector3 Angles => _goal.Angles;

    /// <summary>How many other parts there are between this one and the body.</summary>
    public int Depth { get; }

    /// <summary>On top of everything, right away: how it breathes, and nods along with its voice. In degrees</summary>
    public Vector3 Extra { get; set; }

    /// <summary>It hangs on the body, and is no part of its neck: an arm, a wing or a hat.</summary>
    public bool IsArm { get; set; }

    /// <summary>How far it goes up and down with the breath, in degrees.</summary>
    public float Breath { get; set; }

    public Vector3 Position => _bone.position;

    public bool Carries(Transform thing) => thing.IsChildOf(_bone);

    /// <summary>How far everything that it hangs on has turned, in the directions of the character.</summary>
    public Quaternion TurnOfParent =>
        Quaternion.Inverse(_character.rotation) * _bone.parent.rotation * Quaternion.Inverse(_parentAtRest);

    /// <summary>Nothing that lives starts to move with all its parts at the same moment.</summary>
    /// <param name="wait">Before this part starts, in seconds</param>
    /// <param name="hasRunUp">Not for an eye or a fright: that is there at once</param>
    public void GoTo(PartPose pose, float wait, bool hasRunUp)
    {
        // Told again what it already does, or is about to do
        if (IsSame(pose, _next ?? _goal))
            return;

        _next = pose;
        _wait = wait;
        _hasRunUp = hasRunUp;
        if (wait <= 0)
            Start();
    }

    private void Start()
    {
        if (_next is not { } next)
            return;

        var turn = next.Angles - _goal.Angles;
        _goal = next;
        _next = null;
        if (_hasRunUp && turn.magnitude > SmallTurn)
            _angles.Push(turn * (-RunUp * _speed));
    }

    private static bool IsSame(PartPose one, PartPose other)
    {
        return one.Angles == other.Angles && one.Move == other.Move && one.Sway == other.Sway && one.SwayMove == other.SwayMove;
    }

    /// <summary>A small knock, on top of what it does.</summary>
    /// <param name="speed">In degrees per second</param>
    public void Nudge(Vector3 speed) => _angles.Push(speed);

    /// <summary>
    /// Something hits the character. Its body leans away from that, and what hangs loose on it stays behind first.
    /// </summary>
    /// <param name="axis">Around which it leans away, in the directions of the character. Its length is the strength</param>
    /// <param name="isBody">Everything else hangs on this part</param>
    public void Knock(Vector3 axis, bool isBody)
    {
        if (!isBody && !_isLoose)
            return;

        var speed = isBody ? BodyKnock : Mathf.Max(LooseKnock * _speed, -MostKnock);
        _angles.Push(speed * (_hinge != null ? Vector3.right * Vector3.Dot(axis, _hinge.Value) : axis));
    }

    /// <summary>Right away, without the spring.</summary>
    public void Jump()
    {
        Start();
        _angles.Jump(_goal.Angles);
        _move.Jump(_goal.Move);
        Place(_angles.Value, _move.Value);
    }

    /// <summary>For every frame, before the view asks for its angles.</summary>
    public void Wait(float step)
    {
        _wait -= step;
        if (_wait <= 0)
            Start();
    }

    /// <param name="size">Of the swing, from 0 to 1: nobody waves just as hard all the time</param>
    public void Move(Vector3 angles, float phase, float size, float step)
    {
        _angles.Move(angles, step);
        _move.Move(_goal.Move, step);
        _sway = Vector3.Lerp(_sway, _goal.Sway, Smoothing.Step(SwayFade));
        _swayMove = Vector3.Lerp(_swayMove, _goal.SwayMove, Smoothing.Step(SwayFade));
        phase -= _delay;
        var swing = size * Mathf.Sin(phase) * (1 + Unevenness * Mathf.Sin(phase * UnevenSpeed));
        Place(_angles.Value + _sway * swing + Extra, _move.Value + _swayMove * swing);
    }

    /// <summary>Goes past the spring, for a blink.</summary>
    public void Override(Vector3 angles, float weight) => Turn(Vector3.Lerp(_angles.Value, angles, weight));

    private void Place(Vector3 angles, Vector3 move)
    {
        Turn(angles);
        _bone.localPosition = _placeAtRest + Quaternion.Inverse(_parentAtRest) * new Vector3(-move.x, move.y, move.z) / _parentSize;
    }

    private void Turn(Vector3 angles)
    {
        var turn = _hinge != null ? Quaternion.AngleAxis(angles.x, _hinge.Value) : Quaternion.Euler(angles.x, -angles.y, angles.z);
        _bone.localRotation = Quaternion.Inverse(_parentAtRest) * turn * _atRest;
    }
}
