using UnityEngine;

/// <summary>
/// A bone that turns and moves in the directions of the character, whatever way the bone itself points. A spring drives it,
/// so nothing starts or stops at once.
/// </summary>
public class CharacterJoint
{
    private const float SwayFade = 5;
    // At exactly 1 the formula of the spring would divide by zero
    private const float MostDamping = .999f;

    private readonly Transform _character;
    private readonly Transform _bone;
    private readonly Quaternion _parentAtRest;
    private readonly Quaternion _atRest;
    private readonly Vector3 _placeAtRest;
    private readonly float _parentSize;
    /// <summary>How fast a swing dies out, and how fast it swings, both per second.</summary>
    private readonly float _damping;
    private readonly float _frequency;
    /// <summary>For something that only goes up and down. Null when it turns every way.</summary>
    private readonly Vector3? _hinge;

    private Vector3 _angles;
    private Vector3 _turnSpeed;
    private Vector3 _move;
    private Vector3 _moveSpeed;
    private Vector3 _sway;
    private Vector3 _swayMove;

    public CharacterJoint(Transform character, Transform bone, Vector2 spring, float? heading)
    {
        _character = character;
        _bone = bone;
        var damping = Mathf.Min(spring.y, MostDamping);
        _damping = spring.x * damping;
        _frequency = spring.x * Mathf.Sqrt(1 - damping * damping);
        _parentAtRest = Quaternion.Inverse(character.rotation) * bone.parent.rotation;
        _atRest = Quaternion.Inverse(character.rotation) * bone.rotation;
        _placeAtRest = bone.localPosition;
        _parentSize = bone.parent.lossyScale.x / character.lossyScale.x;
        if (heading != null)
            _hinge = Vector3.Cross(Vector3.up, Quaternion.AngleAxis(-heading.Value, Vector3.up) * Vector3.forward);
    }

    public string Name => _bone.name;

    /// <summary>What the mood asks. The view can add something to its angles, to look at the player.</summary>
    public PartPose Goal { get; set; }

    public Vector3 Position => _bone.position;

    /// <summary>How far everything that it hangs on has turned, in the directions of the character.</summary>
    public Quaternion TurnOfParent => Quaternion.Inverse(_character.rotation) * _bone.parent.rotation * Quaternion.Inverse(_parentAtRest);

    /// <summary>Right away, without the spring.</summary>
    public void Jump()
    {
        _angles = Goal.Angles;
        _move = Goal.Move;
        Place(_angles, _move);
    }

    public void Move(Vector3 angles, float phase, float step)
    {
        var fade = Mathf.Exp(-_damping * step);
        var sine = Mathf.Sin(_frequency * step) / _frequency;
        var cosine = Mathf.Cos(_frequency * step);
        Spring(ref _angles, ref _turnSpeed, angles, fade, sine, cosine);
        Spring(ref _move, ref _moveSpeed, Goal.Move, fade, sine, cosine);
        _sway = Vector3.Lerp(_sway, Goal.Sway, Smoothing.Step(SwayFade));
        _swayMove = Vector3.Lerp(_swayMove, Goal.SwayMove, Smoothing.Step(SwayFade));
        var swing = Mathf.Sin(phase);
        Place(_angles + _sway * swing, _move + _swayMove * swing);
    }

    /// <summary>Goes past the spring, for a blink.</summary>
    public void Override(Vector3 angles, float weight) => Turn(Vector3.Lerp(_angles, angles, weight));

    /// <summary>
    /// Where a damped spring really is after this time. Adding up speeds is simpler, but in slow frames a stiff spring then
    /// shoots further past its goal every time, until the numbers are too large to use.
    /// </summary>
    private void Spring(ref Vector3 value, ref Vector3 speed, Vector3 goal, float fade, float sine, float cosine)
    {
        var offset = value - goal;
        var push = speed + offset * _damping;
        value = goal + fade * (offset * cosine + push * sine);
        speed = fade * (speed * cosine - (push * _damping + offset * (_frequency * _frequency)) * sine);
    }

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
