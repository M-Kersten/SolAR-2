using System.Collections;
using UnityEngine;

/// <summary>
/// While the moon Io hides the Sun, a small blue star comes out close to it: the Earth. When the player points at it, they see how long its light is on
/// its way. A clock on the rail runs, and only when it has run for three quarters of an hour the light is here.
/// </summary>
public class FarEarthView : SightView
{
    /// <summary>As long as Juno's radio needs too. It is between 33 and 54 minutes, because both planets move.</summary>
    private const float Minutes = 45;

    // In seconds
    private const float TravelDuration = 9;
    private const float ArriveDuration = 1.4f;
    private const float ClockPause = 1.2f;

    // The light seems to stand still at first, because it is so far away
    private const float Approach = 2.6f;
    private const float SmallestLight = .0035f;
    private const float LargestLight = .05f;
    private const float ClosestLight = 1.1f;
    private const float Twinkling = .22f;
    private const float TwinkleSpeed = 2.3f;
    private const float StarSpeed = 1.6f;
    /// <summary>How far the sunlight has come over the clouds, just before the Sun itself is there.</summary>
    private const float LastDarkness = .34f;

    private static readonly int SunlightReach = Shader.PropertyToID("_SunlightReach");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField, Tooltip("The Earth. It is too small to be more than a star")]
    private Transform _star;

    [SerializeField, Tooltip("The light that left the Earth, one metre wide")]
    private Renderer _light;

    [SerializeField]
    private AlarmClockView _clock;

    [SerializeField, Tooltip("It waits until the light of the Earth is here")]
    private MovingShadowView _shadow;

    [SerializeField, Tooltip("While the clock runs")]
    private AudioSource _tickSound;

    [SerializeField, Tooltip("When the light is here")]
    private AudioSource _bellSound;

    private GuideController _guideController;
    private MaterialPropertyBlock _look;
    private float _seen;
    private float _flash;
    private float _minutes;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _look = new MaterialPropertyBlock();
        _light.gameObject.SetActive(false);
    }

    /// <summary>The clock knows where it stands only when it is awake too.</summary>
    private void Start() => _clock.Show(0);

    /// <summary>In the light of the Sun nobody can see it.</summary>
    protected override bool CanChoose(int choice) => _seen > .6f;

    public override IEnumerator Show()
    {
        // Nobody asks the player along while they watch
        _guideController.GiveTime();
        _shadow.IsHeld = true;
        _light.gameObject.SetActive(true);
        _tickSound.Play();
        var start = _minutes;
        for (var time = 0f; time < TravelDuration; time += Time.deltaTime)
        {
            var passed = time / TravelDuration;
            _minutes = start + Minutes * Mathf.SmoothStep(0, 1, passed);
            _clock.Show(_minutes);
            _clock.Rattle(Mathf.Clamp01(Mathf.Min(passed, 1 - passed) * 8));
            Fly(Mathf.Pow(passed, Approach));
            yield return null;
        }

        _clock.Rattle(0);
        _tickSound.Stop();
        _bellSound.Play();
        PlayerRig.Vibrate(.4f, .15f);
        for (var time = 0f; time < ArriveDuration; time += Time.deltaTime)
        {
            // All around you, and in the star that it comes from
            _flash = 1 - time / ArriveDuration;
            Fly(1, _flash * _flash);
            yield return null;
        }

        _flash = 0;
        _light.gameObject.SetActive(false);
        yield return new WaitForSeconds(ClockPause);
        _shadow.IsHeld = false;
    }

    public override void Restore()
    {
        base.Restore();
        BeginAgain();
    }

    private void BeginAgain()
    {
        _shadow.IsHeld = false;
        _light.gameObject.SetActive(false);
        _tickSound.Stop();
        (_flash, _minutes) = (0, 0);
        _clock.Rattle(0);
        _clock.Show(0);
    }

    /// <param name="part">Of the way from the Earth to the eyes</param>
    private void Fly(float part, float strength = 1)
    {
        var eyes = PlayerRig.Camera.transform;
        var way = _star.position - eyes.position;
        var place = eyes.position + way.normalized * Mathf.Lerp(way.magnitude, ClosestLight, part);
        _light.transform.SetPositionAndRotation(place, Quaternion.LookRotation(way));
        // Seen from the eyes it gets larger, but slowly
        _light.transform.localScale = Vector3.one * (Mathf.Lerp(SmallestLight, LargestLight, part * part) * 2 * Vector3.Distance(eyes.position, place) * (1 + 3 * (1 - strength)));
        _look.SetFloat(Strength, strength);
        _light.SetPropertyBlock(_look);
    }

    protected override void Update()
    {
        base.Update();
        var isDark = Shader.GetGlobalFloat(SunlightReach) < LastDarkness;
        _seen = Mathf.MoveTowards(_seen, isDark ? 1 : 0, Time.deltaTime / StarSpeed);
        var twinkle = 1 - Twinkling * (.5f + .5f * Mathf.Sin(Time.time * TwinkleSpeed) * Mathf.Sin(Time.time * TwinkleSpeed * .37f));
        SkinOf(0).SetFloat(Strength, _seen * twinkle * (1 + 1.6f * _flash + 1.2f * ButtonOf(0).Progress));
        var eyes = PlayerRig.Camera.transform;
        _star.rotation = Quaternion.LookRotation(_star.position - eyes.position);
    }
}
