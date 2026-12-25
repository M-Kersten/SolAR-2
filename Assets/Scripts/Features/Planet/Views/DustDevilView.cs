using UnityEngine;

/// <summary>A dust devil that walks through the crater, far away. At the end of its way it starts again.</summary>
public class DustDevilView : MonoBehaviour
{
    private const float FadeDistance = 8;

    [SerializeField, Tooltip("Metres, from where it starts")]
    private Vector3 _way = new(-70, 0, 0);

    [SerializeField]
    private float _speed = .5f;

    [SerializeField, Range(0, 1), Tooltip("How far it is when the player lands")]
    private float _headStart = .33f;

    private Vector3 _start;
    private Vector3 _size;
    private float _walked;

    private void Awake()
    {
        _start = transform.localPosition;
        _size = transform.localScale;
        _walked = _headStart * _way.magnitude;
    }

    private void Update()
    {
        var length = _way.magnitude;
        _walked = (_walked + _speed * Time.deltaTime) % length;
        transform.localPosition = _start + _way * (_walked / length);
        // It grows out of the ground, and dies down again
        var grown = Mathf.Clamp01(Mathf.Min(_walked, length - _walked) / FadeDistance);
        transform.localScale = new Vector3(_size.x * grown, _size.y * grown, _size.z * grown);
    }
}
