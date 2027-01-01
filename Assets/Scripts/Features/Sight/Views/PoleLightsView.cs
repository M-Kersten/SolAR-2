using System.Collections;
using UnityEngine;

/// <summary>
/// The polar lights of Jupiter, that never stop. When the player points at the moon Io, particles from its volcanoes stream along the
/// magnetic field of Jupiter, past the deck and down to the pole. Where they hit the air a spot lights up, and then the whole circle of light.
/// </summary>
public class PoleLightsView : SightView
{
    // In seconds. Slow, because a big part of the view changes
    private const float ComingDuration = 5.5f;
    private const float RiseDuration = 2.6f;
    /// <summary>Long enough for the robot to tell what this is.</summary>
    private const float ShineDuration = 9;
    private const float FadeDuration = 6;

    // How bright the curtains are, and how fast they move
    private const float QuietLight = .55f;
    private const float FullLight = 1.7f;
    private const float QuietSpeed = 1;
    private const float FullSpeed = 2.8f;
    private const float Breathing = .20f;
    private const float BreathingSpeed = .21f;
    private const float QuietSpot = .30f;
    private const float FullSpot = 2.1f;
    private const float BuzzStrength = .12f;
    /// <summary>When the stream comes past the deck, as a part of its way.</summary>
    private const float Passing = .55f;

    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Moved = Shader.PropertyToID("_Moved");
    private static readonly int Front = Shader.PropertyToID("_Front");
    /// <summary>For the painting: the light on the clouds of the circle, and of the spot.</summary>
    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField, Tooltip("The circle of light around the pole")]
    private Renderer _circle;

    [SerializeField, Tooltip("Where the particles from Io hit the air. It has a tail")]
    private Renderer _spot;

    [SerializeField, Tooltip("Sparks from Io to the pole")]
    private Renderer _stream;

    [SerializeField, Tooltip("Gets louder with the light. Real polar lights are quiet, this is only how it feels")]
    private AudioSource _hum;

    [SerializeField, Tooltip("When the stream comes past the deck")]
    private AudioSource _passSound;

    [SerializeField, Tooltip("Light on the signs and on the robot, when they are the brightest")]
    private Color _shine = new(.16f, .05f, .13f);

    private GuideController _guideController;
    private MaterialPropertyBlock _look;
    private float _loudest;
    private float _power;
    private float _hit;
    private float _moved;
    /// <summary>How long the light stays. The robot already talks then, so the show itself is over.</summary>
    private float _timeLeft;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _look = new MaterialPropertyBlock();
        _loudest = _hum.volume;
        _hum.volume = 0;
        Send(0, 0);
    }

    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
    }

    public override IEnumerator Show()
    {
        // Nobody asks the player along while they watch
        _guideController.GiveTime();
        _timeLeft = 0;
        var (firstPower, firstHit) = (_power, _hit);
        _hum.Play();
        var hasPassed = false;
        for (var time = 0f; time < ComingDuration; time += Time.deltaTime)
        {
            var passed = time / ComingDuration;
            Send(passed, 1);
            // Around the deck you feel it for a moment
            var close = Mathf.Clamp01(1 - Mathf.Abs(passed - Passing) / .16f);
            PlayerRig.Vibrate(BuzzStrength * 2 * close, Time.deltaTime);
            _hum.volume = _loudest * Mathf.Max(firstPower, .4f * passed);
            if (!hasPassed && passed > Passing - .12f)
            {
                hasPassed = true;
                _passSound.Play();
            }

            yield return null;
        }

        for (var time = 0f; time < RiseDuration; time += Time.deltaTime)
        {
            // First the spot of Io, and from there the light spreads
            _hit = Mathf.SmoothStep(firstHit, 1, time / (RiseDuration * .45f));
            _power = Mathf.SmoothStep(firstPower, 1, (time - RiseDuration * .35f) / (RiseDuration * .65f));
            _hum.volume = _loudest * Mathf.Max(_power, .4f);
            PlayerRig.Vibrate(BuzzStrength * _power, Time.deltaTime);
            yield return null;
        }

        _timeLeft = ShineDuration + FadeDuration;
    }

    public override void Restore()
    {
        base.Restore();
        Calm();
    }

    private void Calm()
    {
        (_power, _hit, _timeLeft) = (0, 0, 0);
        _hum.Stop();
        Send(0, 0);
    }

    /// <param name="front">How far the first sparks are, from Io (0) to the pole (1)</param>
    private void Send(float front, float strength)
    {
        _stream.enabled = strength > 0;
        _look.Clear();
        _look.SetFloat(Front, front);
        _look.SetFloat(Strength, strength);
        _stream.SetPropertyBlock(_look);
    }

    protected override void Update()
    {
        base.Update();
        if (_timeLeft > 0)
            Fade();

        var breath = 1 - Breathing * Mathf.PerlinNoise(Time.time * BreathingSpeed, 3);
        var light = Mathf.Lerp(QuietLight, FullLight, _power) * breath;
        _moved += Mathf.Lerp(QuietSpeed, FullSpeed, _power) * Time.deltaTime;
        var spot = Mathf.Lerp(QuietSpot, FullSpot, _hit) * breath;
        Draw(_circle, light);
        Draw(_spot, spot);
        Shader.SetGlobalVector(StrikeLight, new Vector4(light, spot));
        Shader.SetGlobalVector(PassingLight, _shine * (light / FullLight));
    }

    private void Fade()
    {
        _timeLeft -= Time.deltaTime;
        if (_timeLeft <= 0)
        {
            Calm();
            return;
        }

        var left = Mathf.SmoothStep(0, 1, _timeLeft / FadeDuration);
        (_power, _hit) = (left, left);
        _hum.volume = _loudest * left;
        Send(1, left);
    }

    private void Draw(Renderer curtain, float light)
    {
        _look.Clear();
        _look.SetFloat(Strength, light);
        _look.SetFloat(Moved, _moved);
        curtain.SetPropertyBlock(_look);
    }
}
