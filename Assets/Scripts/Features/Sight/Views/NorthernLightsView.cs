using System.Collections;
using UnityEngine;

/// <summary>
/// Northern lights that slowly move above the snow. When the player points at them, a stream of particles rains down along
/// the magnetic field of the Earth, and where it hits the air the lights become bright. The snow glows along.
/// </summary>
public class NorthernLightsView : SightView
{
    // Slow, because a big part of the view changes
    private const float RainDuration = 2.6f;
    private const float RiseDuration = 2.2f;
    private const float ShineDuration = 5;
    private const float FadeDuration = 4;
    private const float ParticlesPerSecond = 70;

    // How bright the curtains are, and how fast they move
    private const float QuietLight = .62f;
    private const float FullLight = 1.55f;
    private const float QuietSpeed = 1;
    private const float FullSpeed = 2.6f;
    private const float Breathing = .22f;
    private const float BreathingSpeed = .23f;
    private const float BuzzStrength = .10f;
    /// <summary>The light on the snow wanders from left to right and back: how much of it, and how often in a second.</summary>
    private const float Wandering = .42f;
    private const float WanderingSpeed = .035f;

    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Moved = Shader.PropertyToID("_Moved");
    /// <summary>For the painting: the light on the snow of the curtains on the left, of those on the right, and of the bright ones.</summary>
    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField, Tooltip("They fall from high above the curtains")]
    private ParticleSystem _rain;

    [SerializeField, Tooltip("Gets louder with the light. Real northern lights are quiet, this is only how it feels")]
    private AudioSource _hum;

    [SerializeField, Tooltip("Light on the signs and on the robot, when they are the brightest")]
    private Color _shine = new(.05f, .22f, .11f);

    private float _loudest;
    private float _power;
    private float _moved;
    private float _particlesToCome;

    protected override void Awake()
    {
        base.Awake();
        _loudest = _hum.volume;
        _hum.volume = 0;
    }

    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
    }

    public override IEnumerator Show()
    {
        _hum.Play();
        const float total = RainDuration + RiseDuration + ShineDuration + FadeDuration;
        for (var time = 0f; time < total; time += Time.deltaTime)
        {
            var rising = Mathf.SmoothStep(0, 1, (time - RainDuration / 2) / RiseDuration);
            var falling = Mathf.SmoothStep(1, 0, (time - (total - FadeDuration)) / FadeDuration);
            _power = rising * falling;
            _hum.volume = _loudest * _power;
            Rain(time < total - FadeDuration ? Mathf.Clamp01(time / .5f) : 0);
            PlayerRig.Vibrate(BuzzStrength * _power, Time.deltaTime);
            yield return null;
        }

        Calm();
    }

    public override void Restore()
    {
        base.Restore();
        _rain.Clear();
        Calm();
    }

    private void Calm()
    {
        _power = 0;
        _hum.Stop();
    }

    private void Rain(float strength)
    {
        _particlesToCome += ParticlesPerSecond * strength * Time.deltaTime;
        var whole = Mathf.FloorToInt(_particlesToCome);
        _particlesToCome -= whole;
        if (whole > 0)
            _rain.Emit(whole);
    }

    protected override void Update()
    {
        base.Update();
        var breath = 1 - Breathing * Mathf.PerlinNoise(Time.time * BreathingSpeed, 3);
        var light = Mathf.Lerp(QuietLight, FullLight, _power) * breath;
        _moved += Mathf.Lerp(QuietSpeed, FullSpeed, _power) * Time.deltaTime;
        SkinOf(0).SetFloat(Strength, light);
        SkinOf(0).SetFloat(Moved, _moved);
        // Two slow waves that don't go together, so it never repeats itself
        var side = .7f * Mathf.Sin(Time.time * WanderingSpeed * 2 * Mathf.PI) + .3f * Mathf.Sin(Time.time * WanderingSpeed * 15.3f);
        Shader.SetGlobalVector(StrikeLight, new Vector4(light * (.72f + Wandering * side), light * (.72f - Wandering * side), _power * breath));
        Shader.SetGlobalVector(PassingLight, _shine * (light / FullLight));
    }
}
