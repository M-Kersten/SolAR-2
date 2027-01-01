using System.Collections;
using UnityEngine;

/// <summary>
/// The shore of a lake of lava on Io. The player squeezes a little moon, and then the real one does the same: the lava glows, the
/// chimneys spit, and in the end a volcano behind the lake throws up a cloud. That is how Jupiter keeps Io hot.
/// </summary>
public class IoShoreView : SightView
{
    // The last part of the name of the line
    private const string WarmMoment = "Warm";

    /// <summary>For an eruption.</summary>
    private const int Squeezes = 5;
    private const int SqueezesBeforeRemark = 2;
    /// <summary>In between it gets a bit colder, so this is less than all of them together.</summary>
    private const float EruptsAt = .82f;

    // In seconds
    private const float TakeTime = .8f;
    /// <summary>Who doesn't squeeze sees how Jupiter does it.</summary>
    private const float LongestWait = 7;
    private const float BetweenKneading = 1.6f;
    private const float CoolingTime = 26;
    private const float EruptionTime = 19;
    /// <summary>To look at it, before the robot tells what it is.</summary>
    private const float WonderTime = 6;
    private const float FlakesDelay = 8;
    private const float ShakeFade = 1.3f;
    private const float HeatingSpeed = 2.2f;

    // The light on the ground is never still. The first is its strength, the second how much of that comes and goes, and how fast
    private const float LakeLight = .20f;
    private const float LakeWhenHot = .95f;
    private const float LakeFlicker = .45f;
    private const float LakeFlickerSpeed = .6f;
    private const float FireLight = .30f;
    private const float FireWhenHot = 1.6f;
    private const float FireFlicker = .6f;
    private const float FireFlickerSpeed = 4.5f;
    private const float CrackLight = .35f;
    private const float CrackWhenHot = 1.5f;
    private const float CrackFlickerSpeed = 1.1f;

    private const int DropsWithSqueeze = 9;
    private const float DropsPerSecond = 7;
    private const float FlakesPerSecond = 46;

    private const float BuzzStrength = .4f;
    private const float BuzzInterval = .1f;

    /// <summary>For the paintings: the light of the lake, of the chimneys, of the crack along the shore, and of the lava behind the player.</summary>
    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    /// <summary>The same light on the deck and on the robot.</summary>
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");
    private static readonly int PassingFromBelow = Shader.PropertyToID("_PassingFromBelow");
    private static readonly int Power = Shader.PropertyToID("_Power");

    [SerializeField]
    private LittleMoonView _moon;

    [SerializeField]
    private Renderer _lake;

    [SerializeField, Tooltip("Behind the lake")]
    private PlumeView _plume;

    [SerializeField, Tooltip("Drops of lava. They come out of the chimneys")]
    private ParticleSystem _drops;

    [SerializeField, Tooltip("The mouths of the chimneys")]
    private Transform[] _fires;

    [SerializeField, Tooltip("What falls out of the cloud: frost of sulphur")]
    private ParticleSystem _flakes;

    [SerializeField]
    private AudioSource _rumbleSound;

    [SerializeField]
    private AudioSource _eruptionSound;

    [SerializeField, Tooltip("Light on the deck and the robot, when nothing happens")]
    private Color _lakeColor = new(.055f, .016f, .004f);

    [SerializeField, Tooltip("What the eruption adds")]
    private Color _hotColor = new(.20f, .062f, .016f);

    private GuideController _guideController;
    private MaterialPropertyBlock _look;
    private float _loudestRumble;
    private float _loudestEruption;
    /// <summary>What the squeezes add up to, from 0 to 1.</summary>
    private float _heat;
    /// <summary>What you see of that. It follows slowly.</summary>
    private float _shown;
    private float _shake;
    private float _buzzAt;
    private float _dropsToCome;
    private float _flakesToCome;
    private int _squeezes;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _look = new MaterialPropertyBlock();
        _loudestRumble = _rumbleSound.volume;
        _loudestEruption = _eruptionSound.volume;
        _moon.OnSqueezed += Squeeze;
    }

    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        Shader.SetGlobalFloat(PassingFromBelow, 0);
    }

    protected override bool KeepsHandsBusy => true;

    protected override bool CanChoose(int choice) => !_moon.IsTaken;

    public override IEnumerator Show()
    {
        _squeezes = 0;
        _moon.Take();
        yield return new WaitForSeconds(TakeTime);

        var (waited, hasRemarked) = (0f, false);
        while (!_plume.IsErupting)
        {
            var squeezed = _squeezes;
            // Somebody with a moon in their hand is not waiting for the robot
            _guideController.GiveTime();
            if (!_moon.IsTaken)
                FreeHands();
            yield return null;
            // Only a squeeze of the player. Otherwise it gets cold again faster than Jupiter can warm it
            waited = _squeezes > squeezed && !_moon.IsKneaded ? 0 : waited + Time.deltaTime;
            if (waited > LongestWait)
            {
                _moon.Knead();
                waited = LongestWait - BetweenKneading;
            }

            if (hasRemarked || _squeezes < SqueezesBeforeRemark || !CanTalk)
                continue;

            Remark(WarmMoment);
            hasRemarked = true;
        }

        yield return new WaitForSeconds(WonderTime);
    }

    public override void Restore()
    {
        base.Restore();
        _moon.Restore();
        _plume.Restore();
        _drops.Clear();
        _flakes.Clear();
        (_heat, _shown, _shake) = (0, 0, 0);
    }

    /// <summary>The real moon does the same as the little one.</summary>
    private void Squeeze()
    {
        _squeezes++;
        _shake = 1;
        _heat = Mathf.Min(1, _heat + 1f / Squeezes);
        for (var i = 0; i < _fires.Length; i++)
            Spit(i, DropsWithSqueeze);
        if (_heat < EruptsAt || _plume.IsErupting)
            return;

        _plume.Erupt();
        _eruptionSound.Play();
    }

    protected override void Update()
    {
        base.Update();
        _moon.SetWaiting(!IsSeen);
        var isErupting = _plume.IsErupting;
        if (_plume.Lasted > EruptionTime)
            _plume.Stop();
        // Without squeezing it gets cold again, but not in the middle of the eruption
        if (!isErupting || _plume.Lasted > EruptionTime)
            _heat = Mathf.MoveTowards(_heat, 0, Time.deltaTime / CoolingTime);

        _shown = Mathf.Lerp(_shown, _heat, Smoothing.Step(HeatingSpeed));
        _shake = Mathf.MoveTowards(_shake, isErupting ? .45f * _heat : 0, Time.deltaTime / ShakeFade);
        _moon.Heat = _shown;
        Rumble();
        Throw(isErupting);
        Shine();
    }

    private void Rumble()
    {
        SetVolume(_rumbleSound, _loudestRumble * Mathf.Max(_shake, _shown * .35f));
        SetVolume(_eruptionSound, _plume.IsErupting ? _loudestEruption * _shown : 0);
        if (_shake < .05f || Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(BuzzStrength * _shake, BuzzInterval);
    }

    private static void SetVolume(AudioSource sound, float volume)
    {
        sound.volume = volume;
        if (volume > .001f && !sound.isPlaying)
            sound.Play();
        else if (volume <= .001f && sound.isPlaying)
            sound.Stop();
    }

    private void Throw(bool isErupting)
    {
        _dropsToCome += DropsPerSecond * _shown * _shown * Time.deltaTime;
        for (; _dropsToCome >= 1; _dropsToCome--)
            Spit(Random.Range(0, _fires.Length), 1);

        if (isErupting && _plume.Lasted > FlakesDelay)
            _flakesToCome += FlakesPerSecond * _shown * Time.deltaTime;
        var flakes = Mathf.FloorToInt(_flakesToCome);
        _flakesToCome -= flakes;
        if (flakes > 0)
            _flakes.Emit(flakes);
    }

    private void Spit(int fire, int count)
    {
        // The shape of the particle system is a small cone around its own place
        _drops.transform.position = _fires[fire].position;
        _drops.Emit(count);
    }

    private void Shine()
    {
        var lake = Mathf.Lerp(LakeLight, LakeWhenHot, _shown) * (1 - LakeFlicker * Mathf.PerlinNoise(Time.time * LakeFlickerSpeed, 3)) + .25f * _shake;
        var fires = Mathf.Lerp(FireLight, FireWhenHot, _shown) * (1 - FireFlicker * Mathf.PerlinNoise(Time.time * FireFlickerSpeed, 40)) + .6f * _shake;
        var crack = Mathf.Lerp(CrackLight, CrackWhenHot, _shown) * (1 - LakeFlicker * Mathf.PerlinNoise(Time.time * CrackFlickerSpeed, 70)) + .5f * _shake;
        var tongue = Mathf.Lerp(CrackLight, CrackWhenHot, _shown) * (1 - LakeFlicker * Mathf.PerlinNoise(Time.time * CrackFlickerSpeed, 90));
        Shader.SetGlobalVector(StrikeLight, new Vector4(lake, fires, crack, tongue));
        Shader.SetGlobalVector(PassingLight, _lakeColor * (.6f + .4f * lake) + _hotColor * (_shown * lake));
        Shader.SetGlobalFloat(PassingFromBelow, 1);
        _look.SetFloat(Power, Mathf.Clamp01(_shown + .25f * _shake));
        _lake.SetPropertyBlock(_look);
    }
}
