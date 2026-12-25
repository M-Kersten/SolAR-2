using UnityEngine;

/// <summary>
/// A dot that crosses the evening sky from left to right. It hangs in a painting, on a ball around the eyes of the player,
/// so only its direction counts.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class SatelliteView : MonoBehaviour
{
    // Below this it is behind the hills
    private const float Horizon = 3;
    // Slow, because the rocket starts in the middle of the sky
    private const float LightingSpeed = .8f;

    private static readonly int BrightnessProperty = Shader.PropertyToID("_Brightness");

    [SerializeField, Tooltip("In degrees to the right of straight ahead, where it comes up. It goes down as far on the other side")]
    private float _risesAt = -76;

    [SerializeField, Tooltip("Halfway, in degrees")]
    private float _highest = 50;

    [SerializeField, Tooltip("In seconds. Slow enough to follow with a hand")]
    private float _passDuration = 40;

    [SerializeField, Tooltip("How far it is ahead of the other one, as a part of the pass")]
    private float _headStart;

    [SerializeField]
    private float _brightness = 1;

    private Vector3 _size;
    private Renderer _renderer;
    private Material _material;
    private float _progress = 1;
    private float _shift;
    private float _shownBrightness;

    /// <summary>1 is as fast as it should be to listen to.</summary>
    public float Speed { get; set; } = 1;
    public float Brightness { get; set; }
    public bool IsUp => _progress < 1 && Height > Horizon;
    public bool HasSet => _progress >= 1 || (_progress > .5f && Height <= Horizon);
    /// <summary>In the world, seen from the player.</summary>
    public Vector3 Direction => transform.forward;

    private float Height => _highest * Mathf.Sin(Mathf.Clamp01(_progress) * Mathf.PI);

    private void Awake()
    {
        _renderer = GetComponent<Renderer>();
        _material = _renderer.material;
        Brightness = _brightness;
        _size = transform.localScale;
        _renderer.enabled = false;
    }

    private void OnDestroy() => Destroy(_material);

    /// <summary>Starts a new pass. The Earth has turned under it, so it can come up in another place.</summary>
    /// <param name="shift">In degrees to the right</param>
    public void Rise(float shift)
    {
        _shift = shift;
        _progress = _headStart;
        _shownBrightness = 0;
        Speed = 1;
        Brightness = _brightness;
        Move();
    }

    /// <summary>Out of sight at once.</summary>
    public void Remove()
    {
        _progress = 1;
        _renderer.enabled = false;
    }

    private void Update()
    {
        if (_progress >= 1)
            return;

        _progress += Time.deltaTime * Speed / _passDuration;
        Move();
    }

    private void Move()
    {
        transform.localRotation = Quaternion.Euler(-Height, Mathf.Lerp(_risesAt, -_risesAt, _progress) + _shift, 0);
        _shownBrightness = Mathf.MoveTowards(_shownBrightness, IsUp ? Brightness : 0, Time.deltaTime * LightingSpeed);
        _renderer.enabled = _progress < 1 && _shownBrightness > 0;
        _material.SetFloat(BrightnessProperty, _shownBrightness);
        // What is brighter also looks larger. Only its width and height count, because it is drawn endlessly far away
        var glare = Mathf.Max(1, _shownBrightness);
        transform.localScale = Vector3.Scale(_size, new Vector3(glare, glare, 1));
    }
}
