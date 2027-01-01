using UnityEngine;

/// <summary>
/// Something heavy that hangs on a rope, like a bag of sand under a balloon. It swings slowly around the point where it is tied, and a
/// second, faster swing comes and goes. It never hangs quite still, and no two do the same.
/// </summary>
public class HangingThing : MonoBehaviour
{
    private const float Gravity = 9;
    // The two directions are not equally fast, so its underside draws a slow figure and not a line
    private const float OtherPace = .93f;
    private const float SlowSwell = .11f;
    /// <summary>Everything starts somewhere else in its swing. In seconds</summary>
    private const float LongestStart = 60;

    [SerializeField, Tooltip("Where it is tied, seen from its own origin, in metres")]
    private Vector3 _knot = new(0, .16f, 0);

    [SerializeField, Tooltip("From the knot to its middle, in metres. A long rope swings slowly")]
    private float _length = .55f;

    [SerializeField, Tooltip("In degrees")]
    private float _swing = 2.4f;

    private Vector3 _position;
    private Quaternion _rotation;
    private float _start;

    private void Awake()
    {
        _position = transform.localPosition;
        _rotation = transform.localRotation;
        _start = Random.Range(0, LongestStart);
    }

    private void Update()
    {
        var time = _start + Time.time;
        var pace = Mathf.Sqrt(Gravity / _length);
        // Every now and then there is more wind
        var wind = _swing * (.55f + .45f * Mathf.Sin(time * SlowSwell * Mathf.PI));
        var turn = _rotation * Quaternion.Euler(wind * Mathf.Sin(time * pace), 0, .7f * wind * Mathf.Sin(time * pace * OtherPace + 1));
        transform.localRotation = turn;
        transform.localPosition = _position + _rotation * _knot - turn * _knot;
    }
}
