using UnityEngine;

/// <summary>
/// Now and then a stone from space of a few centimetres hits the ground, far away. Without air nothing burns it up on its way, so it comes
/// down everywhere on Mercury. A short flash, a fan of dust that falls back, and no sound.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class FarImpactView : MonoBehaviour
{
    private static readonly int Passed = Shader.PropertyToID("_Passed");

    [SerializeField, Tooltip("Seconds until the first one")]
    private float _first = 24;

    [SerializeField, Tooltip("Seconds between two of them, at least and at most. Never more than one in a minute")]
    private Vector2 _pause = new(65, 120);

    [SerializeField, Tooltip("How long the dust flies, in seconds")]
    private float _duration = 6;

    [SerializeField, Tooltip("Where they hit, in the painting. In this order")]
    private Vector3[] _places;

    private MaterialPropertyBlock _block;
    private Renderer _renderer;
    private float _time;
    private int _next;

    private void Awake()
    {
        _block = new MaterialPropertyBlock();
        _renderer = GetComponent<Renderer>();
        _renderer.enabled = false;
        _time = -_first;
    }

    private void Update()
    {
        _time += Time.deltaTime;
        if (_time < 0)
            return;

        if (_time > _duration)
        {
            _renderer.enabled = false;
            _time = -Random.Range(_pause.x, _pause.y);
            return;
        }

        if (!_renderer.enabled)
        {
            transform.localPosition = _places[_next];
            _next = (_next + 1) % _places.Length;
            _renderer.enabled = true;
        }

        _block.SetFloat(Passed, _time);
        _renderer.SetPropertyBlock(_block);
    }
}
