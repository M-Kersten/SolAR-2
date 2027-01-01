using System.Collections;
using UnityEngine;

/// <summary>
/// The ice at the bottom of the crater. It never saw the sun, so in the light of the mirror it turns to steam. As soon as the
/// light goes somewhere else, that freezes again: nothing is lost.
/// </summary>
[RequireComponent(typeof(DarkThingView))]
public class IceSteamView : MonoBehaviour
{
    private const float HeatDuration = .5f;
    private const float CoolDuration = 1.1f;
    /// <summary>From here on the player sees and hears it.</summary>
    private const float HotEnough = .4f;

    [SerializeField]
    private ParticleSystem _steam;

    [SerializeField, Tooltip("Small pieces of ice that the steam takes along. There is no air, so they fall down in a curve")]
    private ParticleSystem _frost;

    [SerializeField]
    private AudioSource _boilSound;

    [SerializeField]
    private AudioSource _freezeSound;

    [SerializeField, Tooltip("What they say about it when the light is gone")]
    private StoryLine[] _lines;

    private DarkThingView _ice;
    private float _steamRate;
    private float _frostRate;
    private float _loudest;
    private float _heat;

    public StoryLine[] Lines => _lines;
    public bool IsBoiling => _heat > HotEnough;
    /// <summary>Mariner 10 has a photo of it.</summary>
    public bool IsDone => _ice.IsDone;

    private void Awake()
    {
        _ice = GetComponent<DarkThingView>();
        _steamRate = _steam.emission.rateOverTimeMultiplier;
        _frostRate = _frost.emission.rateOverTimeMultiplier;
        _loudest = _boilSound.volume;
        Show();
    }

    /// <summary>For every frame in which there is a mirror.</summary>
    public void Heat(SunMirrorView mirror)
    {
        var light = _ice.LightOf(mirror);
        var wasBoiling = IsBoiling;
        _heat = Mathf.MoveTowards(_heat, light, Time.deltaTime / (light > _heat ? HeatDuration : CoolDuration));
        if (wasBoiling && !IsBoiling)
            _freezeSound.Play();

        // It comes up where the light is
        var spot = _ice.NearestSpot(mirror);
        var place = Vector3.MoveTowards(spot, mirror.LightPlace, Vector3.Distance(spot, mirror.LightPlace) * light);
        place.y = spot.y;
        _steam.transform.position = _frost.transform.position = place;
        Show();
    }

    private void Show()
    {
        var emission = _steam.emission;
        emission.rateOverTimeMultiplier = _steamRate * _heat;
        var frost = _frost.emission;
        frost.rateOverTimeMultiplier = _frostRate * _heat;
        _boilSound.volume = _loudest * _heat;
        if (_heat > 0 != _boilSound.isPlaying)
        {
            if (_heat > 0)
                _boilSound.Play();
            else
                _boilSound.Stop();
        }
    }

    /// <summary>Until the player takes the light away, or has seen enough of it.</summary>
    public IEnumerator WaitUntilCold(float longest)
    {
        for (var waited = 0f; IsBoiling && waited < longest; waited += Time.deltaTime)
            yield return null;
    }
}
