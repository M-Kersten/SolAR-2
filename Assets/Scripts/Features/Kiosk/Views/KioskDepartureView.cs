using DG.Tweening;
using UnityEngine;

/// <summary>
/// How the kiosk leaves the room when the player goes to space: the lamps go off one by one and cool, the guide hops behind the
/// counter, the kiosk trembles until it gets loose, and goes down through a dark seam in the floor.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class KioskDepartureView : MonoBehaviour
{
    private const float LampsOffDuration = .9f;
    private const float GuideDelay = .15f;
    private const float SinkDelay = .85f;
    private const float SinkDuration = 1.5f;
    /// <summary>From the counter to the top of the lamps above the name, in metres.</summary>
    private const float HeightAboveCounter = 1.05f;
    // The guide is under the light when it leaves, and the kiosk is only a shape in the dark
    private const float Darkness = .82f;

    /// <summary>The second bulb above the name goes off a moment later than the first one.</summary>
    private const float SecondBulbDelay = .18f;
    private const float SecondClickVolume = .7f;
    /// <summary>The wire in a bulb cools, and it is red at the end. In seconds until a third is left, for red, green and blue.</summary>
    private static readonly Vector3 Cooling = new(.16f, .09f, .05f);
    private const float CoolingDuration = .9f;

    // It trembles before it gets loose, and scrapes along the floor on its way down. In metres, times per second and degrees
    private const float TrembleDelay = .52f;
    private const float TrembleSize = .0014f;
    private const float TrembleSpeed = 14;
    private const float MostTilt = .55f;
    private const float CreakVolume = .5f;
    private const float TrembleBuzz = .3f;
    private const float TrembleBuzzDuration = .08f;
    private const float KnockVolume = .55f;
    private const float KnockBuzz = .35f;
    private const float KnockBuzzDuration = .06f;

    // The dark spot under the kiosk on the real floor. When the floor opens it becomes a seam. How dark it is
    private const float StandingShade = .34f;
    private const float SeamShade = .8f;
    private const float SeamDuration = .3f;
    private const float SeamCloses = .3f;
    private const float ShadeHeight = .003f;
    /// <summary>From the front of the counter to the middle between the legs, in metres.</summary>
    private const float Middle = .2f;
    private static readonly (float Delay, int Count)[] DustPuffs = { (0, 14), (.4f, 9), (1.1f, 9) };

    private static readonly int GlowFrom = Shader.PropertyToID("_GlowFrom");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int LampsOff = Shader.PropertyToID("_LampsOff");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
    private static readonly Color ColdBulb = new(.30f, .27f, .22f);

    [SerializeField, Tooltip("The bulbs above the name of the kiosk")]
    private Renderer _signBulbs;

    [SerializeField, Tooltip("The bulb whose light becomes the sun")]
    private Renderer _bulb;

    [SerializeField, Tooltip("Hides what is under the real floor")]
    private Renderer _floor;

    [SerializeField, Tooltip("A soft dark spot on the real floor, as large as the kiosk")]
    private Renderer _shade;

    [SerializeField, Tooltip("Comes out of the seam in the floor")]
    private ParticleSystem _dust;

    [SerializeField]
    private KioskGuideView _guide;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _jumpSound;

    [SerializeField]
    private AudioClip _sinkSound;

    [SerializeField]
    private AudioClip _creakSound;

    [SerializeField]
    private AudioClip _knockSound;

    private AudioSource _audioSource;
    private Color _warmGlow;
    private Color _warmBulb;
    private float _allBulbs;
    private Material _shadeMaterial;
    private Sequence _departure;

    private KioskModel _kioskModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    /// <summary>How far the kiosk has gone down, in metres.</summary>
    public float Depth { get; private set; }

    /// <summary>To the right, in metres.</summary>
    public float Shake { get; private set; }

    /// <summary>One side gets loose first. In degrees.</summary>
    public float Tilt { get; private set; }

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _warmGlow = _bulb.sharedMaterial.GetColor(GlowColor);
        _warmBulb = _bulb.sharedMaterial.GetColor(BaseColor);
        _allBulbs = _signBulbs.sharedMaterial.GetFloat(GlowFrom);
        _shadeMaterial = _shade.material;
        _kioskModel = App.Get<KioskModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _kioskModel.OnSunrise += Depart;
        _playerStateModel.OnStateChanged += Return;
        Return(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _kioskModel.OnSunrise -= Depart;
        _playerStateModel.OnStateChanged -= Return;
        Destroy(_signBulbs.material);
        Destroy(_bulb.material);
        Destroy(_shadeMaterial);
    }

    /// <summary>Also when the player has left: then nobody sees it, and the kiosk is ready for the next time.</summary>
    private void Return(PlayerState state)
    {
        _departure.Kill();
        Depth = Shake = Tilt = 0;
        _floor.enabled = false;
        // After the sun rose, the last dust may still come down
        if (state == PlayerState.Intro)
            _dust.Clear();
        Shader.SetGlobalFloat(LampsOff, 0);
        _signBulbs.material.SetFloat(GlowFrom, _allBulbs);
        ShowHeat(_signBulbs, 0);
        ShowHeat(_bulb, 0);
        ShowShade(StandingShade);
        _shade.enabled = state == PlayerState.Intro;
    }

    private void LateUpdate()
    {
        // The kiosk tilts, and its shadow stays on the floor
        if (_shade.enabled)
            _shade.transform.SetPositionAndRotation(OnFloor + Vector3.up * ShadeHeight, Quaternion.Euler(90, 0, 0));
    }

    /// <summary>Between the legs of the kiosk.</summary>
    private Vector3 OnFloor => new(0, _playerRig.FloorHeight, transform.position.z + Middle);

    private void Depart()
    {
        // The left bulb first. They are one mesh, and the glow can start at its middle
        _signBulbs.material.SetFloat(GlowFrom, 0);
        _audioSource.PlayOneShot(_lampSound);

        var bottom = transform.position.y + HeightAboveCounter - _playerRig.FloorHeight;
        _departure = DOTween.Sequence()
            .Append(DOVirtual.Float(0, Darkness, LampsOffDuration, dark => Shader.SetGlobalFloat(LampsOff, dark)))
            .InsertCallback(SecondBulbDelay, () => _audioSource.PlayOneShot(_lampSound, SecondClickVolume))
            .Insert(SecondBulbDelay, Cool(_signBulbs))
            .InsertCallback(GuideDelay, () => _audioSource.PlayOneShot(_jumpSound))
            .Insert(GuideDelay, _guide.JumpDown())
            .Insert(KioskModel.LampDuration, Cool(_bulb))
            .InsertCallback(TrembleDelay, () =>
            {
                _audioSource.PlayOneShot(_creakSound, CreakVolume);
                _playerRig.Vibrate(TrembleBuzz, TrembleBuzzDuration);
            })
            .Insert(TrembleDelay, DOVirtual.Float(StandingShade, SeamShade, SeamDuration, ShowShade).SetEase(Ease.InQuad))
            .Insert(TrembleDelay, DOVirtual.Float(0, SinkDelay + SinkDuration - TrembleDelay, SinkDelay + SinkDuration - TrembleDelay, Tremble)
                .SetEase(Ease.Linear))
            .InsertCallback(SinkDelay, () =>
            {
                _guide.Hide();
                _floor.transform.position = new Vector3(0, _playerRig.FloorHeight, transform.position.z);
                _floor.enabled = true;
                _audioSource.PlayOneShot(_sinkSound);
            })
            // It comes up a little first, as if it gets loose
            .Insert(SinkDelay, DOVirtual.Float(0, bottom, SinkDuration, depth => Depth = depth).SetEase(Ease.InBack, .6f))
            .InsertCallback(SinkDelay + SinkDuration, () =>
            {
                _audioSource.PlayOneShot(_knockSound, KnockVolume);
                _playerRig.Vibrate(KnockBuzz, KnockBuzzDuration);
            })
            .Append(DOVirtual.Float(SeamShade, 0, SeamCloses, ShowShade).SetEase(Ease.InOutSine))
            .AppendCallback(() => _shade.enabled = false)
            .SetLink(gameObject);

        foreach (var (delay, count) in DustPuffs)
            _departure.InsertCallback(SinkDelay + delay, () => BlowDust(count));
    }

    /// <summary>Harder and harder until it is loose. On its way down it scrapes, first on one side and then on the other.</summary>
    /// <param name="time">In seconds</param>
    private void Tremble(float time)
    {
        const float untilLoose = SinkDelay - TrembleDelay;
        var size = time < untilLoose ? time / untilLoose : Mathf.Lerp(.55f, .25f, (time - untilLoose) / SinkDuration);
        Shake = TrembleSize * size * Mathf.Sin(2 * Mathf.PI * TrembleSpeed * time);
        var down = Mathf.Clamp01((time - untilLoose) / SinkDuration);
        Tilt = MostTilt * Mathf.Sin(down * Mathf.PI * 2) * (1 - down * .4f);
    }

    private void BlowDust(int count)
    {
        _dust.transform.position = OnFloor;
        _dust.Emit(count);
    }

    private void ShowShade(float strength) => _shadeMaterial.SetFloat(Strength, strength);

    private Tween Cool(Renderer bulb)
    {
        return DOVirtual.Float(0, CoolingDuration, CoolingDuration, time => ShowHeat(bulb, time)).SetEase(Ease.Linear);
    }

    /// <param name="time">Since it went off, in seconds. 0 when it is on</param>
    private void ShowHeat(Renderer bulb, float time)
    {
        var heat = new Color(Mathf.Exp(-time / Cooling.x), Mathf.Exp(-time / Cooling.y), Mathf.Exp(-time / Cooling.z));
        if (time >= CoolingDuration)
            heat = Color.black;
        bulb.material.SetColor(GlowColor, _warmGlow * heat);
        bulb.material.SetColor(BaseColor, Color.Lerp(ColdBulb, _warmBulb, heat.g));
    }
}
