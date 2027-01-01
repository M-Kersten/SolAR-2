using UnityEngine;

/// <summary>The wind of a planet, that you always hear. Only on a moon or under water it is silent, because there is no air.</summary>
[RequireComponent(typeof(AudioSource))]
public class PlanetWindView : MonoBehaviour
{
    // In seconds
    private const float FadeDuration = 2.5f;

    [SerializeField, Tooltip("Lets the wind give way when somebody talks, for a wind that whistles as high as a voice. Can be empty")]
    private BackgroundSoundView _givesWay;

    private AudioSource _wind;
    private float _loudest;
    private float _strength = 1;

    private void Awake()
    {
        _wind = GetComponent<AudioSource>();
        _loudest = _wind.volume;
    }

    private void Update()
    {
        var hasAir = SurroundingsView.Current is Surroundings.Air or Surroundings.Cold;
        _strength = Mathf.MoveTowards(_strength, hasAir ? 1 : 0, Time.deltaTime / FadeDuration);
        if (_givesWay != null)
            _givesWay.Strength = _strength;
        else
            _wind.volume = _loudest * _strength;
    }
}
