using UnityEngine;

/// <summary>Something without weight is never quite still: it slowly goes up and down and rolls a little.</summary>
public class Floating : MonoBehaviour
{
    private const float HeightSpeed = .5f;
    private const float RollSpeed = .31f;

    [SerializeField, Tooltip("In metres")]
    private float _height = .04f;

    [SerializeField, Tooltip("In degrees")]
    private float _roll = 2.3f;

    private Vector3 _position;
    private Quaternion _rotation;

    private void Awake()
    {
        _position = transform.localPosition;
        _rotation = transform.localRotation;
    }

    private void Update()
    {
        transform.localPosition = _position + Vector3.up * (_height * Mathf.Sin(Time.time * HeightSpeed));
        transform.localRotation = _rotation * Quaternion.Euler(0, 0, _roll * Mathf.Sin(Time.time * RollSpeed));
    }
}
