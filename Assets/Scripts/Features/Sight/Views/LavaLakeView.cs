using System.Collections;
using UnityEngine;

/// <summary>
/// A lake of lava in the top of a volcano. It glows all the time, and the walls of the crater glow along. When the player
/// points at it, a fountain of lava comes up in the middle.
/// </summary>
public class LavaLakeView : SightView
{
    private const float RumbleDuration = 1.5f;
    private const float FountainDuration = 5.5f;
    private const float FallDuration = 3;
    private const float JetsPerSecond = 46;
    private const float BlobsPerSecond = 120;
    private const float SmokePerSecond = 2.6f;
    /// <summary>The lake comes up a little, in metres.</summary>
    private const float Rise = 2.2f;
    /// <summary>While the fountain gets ready, the lake is already this much brighter. A part of what it is during the fountain.</summary>
    private const float Waking = .35f;

    // The light on the walls is never still. The first is its strength, the others are parts of that light, and how fast it changes
    private const float LakeLight = 1;
    private const float BrighterLake = .6f;
    private const float Flicker = .42f;
    private const float FlickerSpeed = .55f;
    private const float FountainFlicker = .22f;
    private const float FountainFlickerSpeed = 6;
    /// <summary>The hot seams in the ground around the player, and the chimney. They breathe.</summary>
    private const float SeamLight = 1.3f;
    private const float SeamFlicker = .55f;
    private const float SeamFlickerSpeed = .8f;

    private const float BuzzStrength = .3f;
    private const float BuzzInterval = .1f;

    /// <summary>For the paintings: the light of the left half of the lake, of the fountain, of the right half, and of the seams.</summary>
    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    /// <summary>The same light on the signs and on the robot.</summary>
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");
    private static readonly int PassingFromBelow = Shader.PropertyToID("_PassingFromBelow");
    /// <summary>For the lake itself: how strong the fountain is.</summary>
    private static readonly int LakePower = Shader.PropertyToID("_LakePower");

    [SerializeField]
    private Transform _lake;

    [SerializeField, Tooltip("The thick jet in the middle of the fountain")]
    private ParticleSystem _column;

    [SerializeField, Tooltip("The drops around it")]
    private ParticleSystem _fountain;

    [SerializeField]
    private ParticleSystem _smoke;

    [SerializeField]
    private AudioSource _rumbleSound;

    [SerializeField]
    private AudioSource _fountainSound;

    [SerializeField, Tooltip("Light on the signs, when there is no fountain")]
    private Color _lakeLight = new(.10f, .035f, .01f);

    [SerializeField, Tooltip("What the fountain adds")]
    private Color _fountainLight = new(.42f, .16f, .05f);

    private Vector3 _lakePlace;
    private float _loudest;
    /// <summary>From 0 to 1.</summary>
    private float _power;
    private float _jetsToCome;
    private float _blobsToCome;
    private float _smokeToCome;
    private float _buzzAt;

    protected override void Awake()
    {
        base.Awake();
        _lakePlace = _lake.localPosition;
        _loudest = _fountainSound.volume;
    }

    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        Shader.SetGlobalFloat(PassingFromBelow, 0);
        Shader.SetGlobalFloat(LakePower, 0);
    }

    public override IEnumerator Show()
    {
        _rumbleSound.Play();
        for (var time = 0f; time < RumbleDuration; time += Time.deltaTime)
        {
            Buzz(time / RumbleDuration);
            // The lake already gets brighter
            Shine(Waking * Mathf.SmoothStep(0, 1, time / RumbleDuration));
            yield return null;
        }

        _fountainSound.Play();
        const float total = FountainDuration + FallDuration;
        for (var time = 0f; time < total; time += Time.deltaTime)
        {
            var strength = Mathf.SmoothStep(.35f, 1, time / .7f) * Mathf.SmoothStep(1, 0, (time - FountainDuration) / FallDuration);
            Shine(strength);
            Throw(time < FountainDuration ? strength : 0);
            Buzz(strength);
            _fountainSound.volume = _loudest * strength;
            yield return null;
        }

        CoolDown();
    }

    public override void Restore()
    {
        base.Restore();
        _column.Clear();
        _fountain.Clear();
        _smoke.Clear();
        CoolDown();
    }

    private void CoolDown()
    {
        _fountainSound.Stop();
        Shine(0);
    }

    private void Shine(float power)
    {
        _power = power;
        _lake.localPosition = _lakePlace + Vector3.up * (Rise * power);
    }

    private void Throw(float strength)
    {
        _jetsToCome += JetsPerSecond * strength * Time.deltaTime;
        _blobsToCome += BlobsPerSecond * strength * Time.deltaTime;
        _smokeToCome += SmokePerSecond * strength * Time.deltaTime;
        _jetsToCome -= Emit(_column, _jetsToCome);
        _blobsToCome -= Emit(_fountain, _blobsToCome);
        _smokeToCome -= Emit(_smoke, _smokeToCome);
    }

    private static int Emit(ParticleSystem particles, float count)
    {
        var whole = Mathf.FloorToInt(count);
        if (whole > 0)
            particles.Emit(whole);
        return whole;
    }

    private void Buzz(float strength)
    {
        if (Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(BuzzStrength * strength, BuzzInterval);
    }

    protected override void Update()
    {
        base.Update();
        // The left and the right half change apart from each other, so the light wanders over the walls
        var left = LightOfLake(0);
        var right = LightOfLake(50);
        var fountain = _power * (1 - FountainFlicker * Mathf.PerlinNoise(Time.time * FountainFlickerSpeed, 7));
        var seams = SeamLight * (1 - SeamFlicker * Mathf.PerlinNoise(Time.time * SeamFlickerSpeed, 90));
        Shader.SetGlobalVector(StrikeLight, new Vector4(left, fountain, right, seams));
        Shader.SetGlobalVector(PassingLight, _lakeLight * ((left + right) / 2) + _fountainLight * fountain);
        Shader.SetGlobalFloat(PassingFromBelow, 1);
        Shader.SetGlobalFloat(LakePower, _power);
    }

    private float LightOfLake(float seed) =>
        LakeLight * (1 - Flicker * Mathf.PerlinNoise(Time.time * FlickerSpeed, seed) + BrighterLake * _power);
}
