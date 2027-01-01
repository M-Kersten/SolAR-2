using UnityEngine;

/// <summary>
/// Something without weight is never quite still: it slowly goes up and down, drifts aside and turns a little. Two things
/// next to each other never do that in step.
/// </summary>
public class Floating : MonoBehaviour
{
    private const float HeightSpeed = .5f;
    private const float RollSpeed = .31f;
    // On top of the first wave there is a second one that doesn't fit into it, so it never does the same thing twice
    private const float SecondWave = 1.73f;
    private const float SecondPart = .35f;
    /// <summary>Sideways it goes this part of its height, and it nods and turns this part of its roll.</summary>
    private const float Aside = .5f;
    private const float Nod = .6f;
    /// <summary>Everything starts somewhere else in its waves. In seconds</summary>
    private const float LongestStart = 60;

    [SerializeField, Tooltip("In metres")]
    private float _height = .04f;

    [SerializeField, Tooltip("In degrees")]
    private float _roll = 2.3f;

    private Vector3 _position;
    private Quaternion _rotation;
    private float _start;
    private float _pace;

    private void Awake()
    {
        _position = transform.localPosition;
        _rotation = transform.localRotation;
        _start = Random.Range(0, LongestStart);
        _pace = Random.Range(.85f, 1.15f);
    }

    private void Update()
    {
        var time = (_start + Time.time) * _pace;
        transform.localPosition = _position + _height * new Vector3(
            Aside * Wave(time * HeightSpeed * .71f),
            Wave(time * HeightSpeed),
            Aside * Wave(time * HeightSpeed * .57f + 2));
        transform.localRotation = _rotation * Quaternion.Euler(
            Nod * _roll * Wave(time * RollSpeed * .83f + 1),
            Nod * _roll * Wave(time * RollSpeed * .61f + 3),
            _roll * Wave(time * RollSpeed));
    }

    /// <summary>From about -1 to 1.</summary>
    private static float Wave(float phase) => (Mathf.Sin(phase) + SecondPart * Mathf.Sin(phase * SecondWave)) / (1 + SecondPart);
}
