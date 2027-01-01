using UnityEngine;

/// <summary>
/// Brings something to a place that can move itself, like a hand. It goes through the air in an arc, and whoever catches
/// it feels that: it is a bit larger for a moment. After that it stays there.
/// </summary>
public class Flight
{
    /// <summary>How high it goes, as a part of the way.</summary>
    private const float Arc = .22f;
    /// <summary>How much larger it gets when it is caught, and in which last part of the flight.</summary>
    private const float Catch = .12f;
    private const float StartOfCatch = .72f;

    private readonly Transform _thing;
    private readonly float _duration;
    private Vector3 _start;
    private Quaternion _startTurn;
    private float _startSize;
    /// <summary>From 0 to 1.</summary>
    private float _passed = 1;

    /// <param name="duration">In seconds</param>
    public Flight(Transform thing, float duration)
    {
        _thing = thing;
        _duration = duration;
    }

    public bool IsOver => _passed >= 1;

    /// <summary>It leaves from where it is now.</summary>
    public void Begin()
    {
        _passed = 0;
        _thing.GetPositionAndRotation(out _start, out _startTurn);
        _startSize = _thing.localScale.x;
    }

    /// <summary>For every frame, also when it is already there.</summary>
    public void Move(Vector3 place, Quaternion turn, float size)
    {
        _passed = Mathf.Min(1, _passed + Time.deltaTime / _duration);
        var part = Mathf.SmoothStep(0, 1, _passed);
        var arc = Vector3.up * (Arc * Vector3.Distance(_start, place) * Mathf.Sin(part * Mathf.PI));
        var caught = 1 + Catch * Mathf.Sin(Mathf.InverseLerp(StartOfCatch, 1, _passed) * Mathf.PI);
        _thing.SetPositionAndRotation(Vector3.Lerp(_start, place, part) + arc, Quaternion.Slerp(_startTurn, turn, part));
        _thing.localScale = Vector3.one * (Mathf.Lerp(_startSize, size, part) * caught);
    }
}
