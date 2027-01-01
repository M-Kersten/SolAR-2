using UnityEngine;

/// <summary>
/// Takes a moon around its planet. The parent is the planet, with the pole of the orbit above. The moon itself does not turn: its shader does that,
/// just as fast as it goes round, so the same side stays towards the planet and the Sun keeps shining from its own side.
/// </summary>
public class OrbitView : MonoBehaviour
{
    [SerializeField, Tooltip("Seconds in one round. Seen from above it goes round like the hands of a clock")]
    private float _round = 240;

    private Vector3 _start;

    private void Awake() => _start = transform.localPosition;

    private void Update() => transform.localPosition = Quaternion.Euler(0, Time.time / _round % 1 * 360, 0) * _start;
}
