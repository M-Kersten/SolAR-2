using UnityEngine;

/// <summary>
/// The small planetarium on the bookcase: a brass machine with an arm for every planet. Compared to each other they go as fast as
/// the real ones, so Mercury races around the Sun and Neptune seems to stand still.
/// </summary>
public class PlanetariumView : MonoBehaviour
{
    /// <summary>In which the Earth goes around once, in seconds.</summary>
    private const float YearDuration = 30;
    /// <summary>How many years of the Earth every planet needs, from Mercury to Neptune.</summary>
    private static readonly float[] Years = { .241f, .615f, 1, 1.88f, 11.9f, 29.4f, 83.7f, 163.7f };

    [SerializeField, Tooltip("From Mercury to Neptune")]
    private Transform[] _arms;

    private float[] _starts;

    private void Awake()
    {
        _starts = new float[_arms.Length];
        for (var i = 0; i < _starts.Length; i++)
            _starts[i] = _arms[i].localEulerAngles.y;
    }

    private void Update()
    {
        // Seen from above the north pole of the Sun, all of them go against the clock
        for (var i = 0; i < _arms.Length; i++)
            _arms[i].localRotation = Quaternion.Euler(0, _starts[i] - 360 * Mathf.Repeat(Time.time / (YearDuration * Years[i]), 1), 0);
    }
}
