using UnityEngine;

/// <summary>
/// Rain on Titan. The drops are larger than on Earth and fall five times as slow, because the moon pulls less and its air is thick. They make rings in the
/// pools. The shaders move them, so here are only the beginning and the end.
/// </summary>
public class MethaneRainView : MonoBehaviour
{
    /// <summary>Per second, for the sound.</summary>
    private const float SoundSpeed = .35f;
    /// <summary>In seconds. The last drops still have to come down.</summary>
    private const float Longest = 9;

    private static readonly int Clock = Shader.PropertyToID("_Clock");
    private static readonly int End = Shader.PropertyToID("_End");

    [SerializeField]
    private Renderer _drops;

    [SerializeField, Tooltip("In the pools")]
    private Renderer _rings;

    [SerializeField]
    private AudioSource _sound;

    private MaterialPropertyBlock _look;
    private float _volume;
    /// <summary>In seconds since it began. Below zero there is no rain.</summary>
    private float _clock = -1;
    private float _end;

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        _volume = _sound.volume;
        _sound.volume = 0;
        Show(false);
    }

    /// <summary>The first drops still have to come down.</summary>
    public void Begin()
    {
        if (_clock >= 0 && _end == float.MaxValue)
            return;

        (_clock, _end) = (0, float.MaxValue);
        _sound.Play();
        Show(true);
    }

    public void Stop()
    {
        if (_clock >= 0 && _end == float.MaxValue)
            _end = _clock;
    }

    private void Update()
    {
        if (_clock < 0)
            return;

        _clock += Time.deltaTime;
        _sound.volume = Mathf.MoveTowards(_sound.volume, _clock < _end ? _volume : 0, _volume * SoundSpeed * Time.deltaTime);
        if (_clock > _end + Longest)
        {
            _clock = -1;
            _sound.Stop();
            Show(false);
            return;
        }

        _look.SetFloat(Clock, _clock);
        _look.SetFloat(End, Mathf.Min(_end, 1e6f));
        _drops.SetPropertyBlock(_look);
        _rings.SetPropertyBlock(_look);
    }

    private void Show(bool isRaining) => _drops.enabled = _rings.enabled = isRaining;
}
