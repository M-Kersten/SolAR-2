using System.Collections;
using UnityEngine;

/// <summary>
/// Five minutes after the launch, above the dark side of the Earth. The last part of the rocket drifts there without a sound. Its
/// nose flies off, Sputnik slides out, its four antennas spring open, and it beeps for the first time. Then the sun comes up
/// behind it.
/// </summary>
public class FirstOrbitView : MonoBehaviour
{
    // Moods of Sputnik
    private const string Folded = "Fold";
    private const string Free = "Surprised";
    private const string Beeping = "Beep";
    private const string Proud = "Happy";

    // In seconds
    private const float QuietBefore = 1.4f;
    private const float NoseDuration = 9;
    private const float NoseHeadStart = 1.9f;
    private const float SlideDuration = 2.6f;
    private const float AntennasBefore = .35f;
    private const float TurnDuration = 3.6f;
    private const float BeepsAfter = 1.3f;
    private const float SunriseDuration = 10;
    private const float MoonDuration = 2.2f;
    private const float DriftDuration = 70;

    // In metres
    private const float NoseSpeed = .62f;
    private const float NoseRise = .34f;
    /// <summary>In degrees for every second.</summary>
    private static readonly Vector3 NoseTumble = new(5, 9, -13);
    private const float SlideDistance = .98f;
    /// <summary>Nothing brakes in space. It starts at .9 metres per second, and goes on slowly until it turns to the player.</summary>
    private const float SlideFade = 2.2f;
    /// <summary>In metres per second: what pushes Sputnik away pushes the rocket back.</summary>
    private const float StageRecoil = .045f;
    /// <summary>In degrees per second. Nobody steers it any more.</summary>
    private static readonly Vector3 StageTumble = new(.3f, .8f, -.5f);
    private const float StageDrift = 1.6f;
    private const float Bobbing = .035f;

    /// <summary>More than 1.2 is everywhere.</summary>
    private const float SunEverywhere = 1.25f;

    private static readonly int SunlightReach = Shader.PropertyToID("_SunlightReach");
    private static readonly int PlanetShine = Shader.PropertyToID("_PlanetShine");
    private static readonly int FromAbove = Shader.PropertyToID("_KeyColor");
    private static readonly int FromBelow = Shader.PropertyToID("_GroundColor");

    [SerializeField]
    private PaintedStopView _stop;

    [SerializeField, Tooltip("The last part of the rocket. Its nose points along X")]
    private Transform _stage;

    [SerializeField]
    private Transform _nose;

    [SerializeField, Tooltip("The middle of Sputnik. It turns around that")]
    private Transform _ball;

    [SerializeField]
    private SpacecraftView _sputnik;

    [SerializeField, Tooltip("Where Sputnik floats in the end, with its face to the player")]
    private Transform _free;

    [SerializeField, Tooltip("Its front points where the sunlight goes")]
    private Transform _sun;

    [SerializeField]
    private Color _sunColor = Color.white;

    [SerializeField]
    private float _sunLight = 2.4f;

    [SerializeField, Tooltip("Light that comes back from the air and the clouds when the sun is up, in linear color")]
    private Vector3 _morningShine;

    [SerializeField, Tooltip("From all sides, when the sun is up. Measured in the painting")]
    private PlaceLight _morningAround;

    [SerializeField, Tooltip("Sputnik is as shiny as a mirror, so in the morning it gets another color")]
    private Renderer _shell;

    [SerializeField, Tooltip("What its lower half mirrors then: the clouds in the first light")]
    private Color _morningClouds = Color.white;

    [SerializeField, Tooltip("What shines on it then")]
    private Color _morningLight = Color.white;

    [SerializeField]
    private AudioSource _noseSound;

    [SerializeField]
    private AudioSource _looseSound;

    [SerializeField]
    private AudioSource _antennaSound;

    [SerializeField]
    private AudioSource _beep;

    private MaterialPropertyBlock _shellColors;
    private PaintedPlaceView _place;
    private Vector3 _stagePlace;
    private Quaternion _stageTurn;
    private float _startedAt = float.PositiveInfinity;
    private float _looseAt = float.PositiveInfinity;
    private float _freeAt;
    private Vector3 _ballOnStage;
    private Vector3 _ballStart;
    private Vector3 _ballWay;
    /// <summary>From 0 = it goes where the push sends it, to 1 = where it floats next to the player.</summary>
    private float _closeness;
    private bool _isFree;

    public SpacecraftView Sputnik => _sputnik;
    public Transform Ball => _ball;
    /// <summary>To let it say something.</summary>
    public AudioSource Voice => _beep;

    private void Awake()
    {
        _shellColors = new MaterialPropertyBlock();
        _place = GetComponentInParent<PaintedPlaceView>();
        _stagePlace = _stage.localPosition;
        _stageTurn = _stage.localRotation;
        _ballOnStage = _ball.localPosition - _stagePlace;
    }

    private void OnDisable() => Shader.SetGlobalFloat(SunlightReach, 0);

    /// <summary>While the player is still in the clouds.</summary>
    public IEnumerator Prepare()
    {
        _startedAt = Time.time;
        // It begins with something else, all by itself
        yield return null;
        _sputnik.Feel(Folded);
    }

    private void Update()
    {
        // Nothing in space stands still, but it all goes very slowly
        var time = Mathf.Max(0, Time.time - _startedAt);
        var loose = Mathf.Max(0, Time.time - _looseAt);
        _stage.localPosition = _stagePlace + _stageTurn * Vector3.left * (StageDrift * time / DriftDuration + StageRecoil * loose);
        _stage.localRotation = _stageTurn * Quaternion.Euler(StageTumble * (loose * Mathf.Min(1, loose / 3)));
        if (loose <= 0)
        {
            _ball.localPosition = _stage.localPosition + _ballOnStage;
            return;
        }

        var slid = (1 - Mathf.Exp(-SlideFade * loose / SlideDuration)) / (1 - Mathf.Exp(-SlideFade));
        var bobbing = _isFree ? Bobbing * Mathf.Sin((Time.time - _freeAt) * .8f) : 0;
        _ball.localPosition = Vector3.Lerp(_ballStart + _ballWay * slid, _free.localPosition + Vector3.up * bobbing, _closeness);
    }

    public IEnumerator LetGo()
    {
        yield return new WaitForSeconds(QuietBefore);
        _noseSound.Play();
        StartCoroutine(LoseNose());
        yield return new WaitForSeconds(NoseHeadStart);

        _looseSound.Play();
        // It was fastened to the rocket, and from now on it goes its own way
        _ballStart = _ball.localPosition;
        _ballWay = _ball.parent.InverseTransformDirection(_stage.right) * SlideDistance;
        _looseAt = Time.time;
        yield return new WaitForSeconds(SlideDuration);

        _antennaSound.PlayDelayed(AntennasBefore);
        yield return new WaitForSeconds(AntennasBefore);
        _sputnik.Feel(Free);
        yield return TurnToPlayer();
        yield return new WaitForSeconds(BeepsAfter);
        _sputnik.Feel(Beeping);
    }

    private IEnumerator LoseNose()
    {
        var (start, turn) = (_nose.localPosition, _nose.localRotation);
        for (var time = 0f; time < NoseDuration; time += Time.deltaTime)
        {
            var up = NoseRise * time * time / NoseDuration * 2;
            _nose.localPosition = start + Vector3.right * (NoseSpeed * time) + Vector3.up * up;
            _nose.localRotation = turn * Quaternion.Euler(NoseTumble * (time * Mathf.Min(1, time / 2)));
            yield return null;
        }

        _nose.gameObject.SetActive(false);
    }

    private IEnumerator TurnToPlayer()
    {
        var turn = _ball.localRotation;
        for (var time = 0f; time < TurnDuration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / TurnDuration);
            _closeness = passed;
            _ball.localRotation = Quaternion.Slerp(turn, _free.localRotation, passed);
            yield return null;
        }

        _ball.localRotation = _free.localRotation;
        _closeness = 1;
        _freeAt = Time.time;
        _isFree = true;
    }

    /// <summary>In real life that took a bit longer: every hour and a half it came up again.</summary>
    public IEnumerator SeeSunrise()
    {
        var moon = _stop.Brightness;
        for (var time = 0f; time < MoonDuration; time += Time.deltaTime)
        {
            _stop.Brightness = Mathf.Lerp(moon, 0, time / MoonDuration);
            yield return null;
        }

        _stop.Light.transform.rotation = _sun.rotation;
        _stop.Light.color = _sunColor;
        _sputnik.Feel(Proud);
        for (var time = 0f; time < SunriseDuration; time += Time.deltaTime)
        {
            ShowMorning(time / SunriseDuration);
            yield return null;
        }

        ShowMorning(1);
    }

    /// <param name="passed">From 0 to 1</param>
    private void ShowMorning(float passed)
    {
        // The story runs on the meadow, so it can take one more step after the player left and OnDisable took the light away
        if (!isActiveAndEnabled)
            return;

        Shader.SetGlobalFloat(SunlightReach, SunEverywhere * passed);
        Shader.SetGlobalVector(PlanetShine, Vector3.Lerp(_stop.Shine, _morningShine, passed));
        _place.Shine(PlaceLight.Lerp(_stop.LightAround, _morningAround, passed));
        _stop.Brightness = _sunLight * Mathf.SmoothStep(0, 1, passed);

        var night = _shell.sharedMaterial;
        _shellColors.SetColor(FromAbove, Color.Lerp(night.GetColor(FromAbove), _morningLight, passed));
        _shellColors.SetColor(FromBelow, Color.Lerp(night.GetColor(FromBelow), _morningClouds, passed));
        _shell.SetPropertyBlock(_shellColors);
    }
}
