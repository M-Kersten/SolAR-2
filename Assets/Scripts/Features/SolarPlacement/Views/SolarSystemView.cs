using System.Linq;
using UnityEngine;

/// <summary>
/// The solar system in the room of the player. It passes on the light of the sun to everything around it: the planets, the
/// props, the paper and the robot. When the player comes back from a planet, that light goes from the sun outwards again.
/// </summary>
public class SolarSystemView : MonoBehaviour
{
    // The part of a poster that an orbit must not cross, in metres from the middle of its rod
    private static readonly Rect Poster = Rect.MinMaxRect(-.33f, -.75f, .33f, .05f);
    private static readonly int ModelSun = Shader.PropertyToID("_ModelSun");
    private static readonly int YoungSun = Shader.PropertyToID("_YoungSun");
    /// <summary>On the robot, at a metre from the sun, compared to the flash when the sun starts to shine.</summary>
    private const float SunOnRobot = .85f;
    /// <summary>The player can make the sun twice as large, and then it is not four times as bright.</summary>
    private const float BrightestSun = 2.5f;

    // After a trip, in seconds. First the sun gets brighter, then its light arrives at one planet after the other
    private const float FirstArrival = .3f;
    private const float ArrivalStep = .17f;
    private const float ArrivalDuration = .6f;
    private const float AllArrived = 3;
    /// <summary>Of the sun and the planets, before the light gets there.</summary>
    private const float LightBefore = .12f;
    /// <summary>The stones are between the fourth and the fifth planet.</summary>
    private const float BeltNumber = 3.5f;
    /// <summary>So many places on an orbit are checked, about 10 cm from each other.</summary>
    private const int OrbitSteps = 200;
    /// <summary>In metres around the middle of a poster.</summary>
    private const float PosterClear = .45f;

    public GameObject Planets;
    public GameObject Sun;

    [SerializeField, Tooltip("The stones between Mars and Jupiter")]
    private AsteroidBeltView _belt;

    private OrbitLine[] _orbits;
    /// <summary>One for each orbit.</summary>
    private PlanetView[] _planets;
    private SunView _sunView;
    private Light _sunlight;
    private float _normalLight;
    private PlanetBirthView _birth;
    /// <summary>In seconds since the player is back from a planet.</summary>
    private float _arrival = AllArrived;
    private bool _isBlack;
    private bool _wasOnPlanet;
    private Transform _poster;
    private (Transform Middle, Rect Size)? _screen;
    private FaderModel _faderModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    /// <summary>How many of the stones between Mars and Jupiter are there, from 0 to 1. None, until the planets are born.</summary>
    public float Leftovers { get; set; } = 1;

    private void Awake()
    {
        _orbits = Planets.GetComponentsInChildren<OrbitLine>(true).OrderBy(orbit => orbit.transform.localScale.x).ToArray();
        _planets = _orbits.Select(orbit => orbit.transform.parent.GetComponentInChildren<PlanetView>(true)).ToArray();
        _sunView = Sun.GetComponent<SunView>();
        _sunlight = Sun.GetComponentInChildren<Light>(true);
        _normalLight = _sunlight.intensity;
        _birth = GetComponentInChildren<PlanetBirthView>(true);
        _faderModel = App.Get<FaderModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += UpdateVisibility;
        _planetModel.OnVisitChanged += RemovePoster;
        _planetModel.OnPosterHung += HangPoster;
        _planetModel.OnPointedAtChanged += UpdatePointedAt;
        _faderModel.OnReveal += Reveal;
        Planets.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= UpdateVisibility;
        _planetModel.OnVisitChanged -= RemovePoster;
        _planetModel.OnPosterHung -= HangPoster;
        _planetModel.OnPointedAtChanged -= UpdatePointedAt;
        _faderModel.OnReveal -= Reveal;
        HideSunlight();
    }

    /// <summary>Already before the player is in space, because they see how the planets are born.</summary>
    public void ShowPlanets() => Planets.SetActive(true);

    private void UpdateVisibility(PlayerState state)
    {
        Planets.SetActive(state == PlayerState.Space);
        Sun.SetActive(state is PlayerState.Placing or PlayerState.Space);
        _arrival = state == PlayerState.Space && _wasOnPlanet ? 0 : AllArrived;
        _isBlack = _faderModel.IsFading;
        _wasOnPlanet = state == PlayerState.Surface;
        if (Sun.activeSelf)
            Shine();
        else
            HideSunlight();
    }

    /// <summary>The place that the player comes from is gone, and they start to see again.</summary>
    private void Reveal() => _isBlack = false;

    /// <summary>In every frame, because the player can move the sun, and it breathes when the planets are born.</summary>
    private void LateUpdate()
    {
        if (!Sun.activeInHierarchy)
            return;

        if (!_isBlack && _arrival < AllArrived)
            _arrival += Time.deltaTime;
        Shine();
    }

    private void Shine()
    {
        var light = _sunlight.intensity / _normalLight;
        var arrived = Mathf.Lerp(LightBefore, 1, Mathf.SmoothStep(0, 1, _arrival / ArrivalDuration));
        _sunView.Light = light * arrived;

        // What hangs around the sun gets its light from a real distance. A sun that is still rising has less of it
        var size = transform.lossyScale.x;
        Vector4 sun = Sun.transform.position;
        sun.w = light * arrived * Mathf.Min(BrightestSun, size * size);
        Shader.SetGlobalVector(ModelSun, sun);
        sun.w = sun.w * SunOnRobot + _birth.Flash;
        Shader.SetGlobalVector(YoungSun, sun);

        if (!Planets.activeInHierarchy)
            return;

        for (var i = 0; i < _orbits.Length; i++)
        {
            var part = ArrivedAt(i);
            _planets[i].Ball.Light = light * Mathf.Lerp(LightBefore, 1, part);
            _orbits[i].Light = part;
        }

        _belt.Shown = Leftovers * ArrivedAt(BeltNumber);
    }

    /// <summary>How much of the light is there, from 0 to 1.</summary>
    private float ArrivedAt(float planet) =>
        Mathf.SmoothStep(0, 1, (_arrival - FirstArrival - planet * ArrivalStep) / ArrivalDuration);

    /// <summary>At the kiosk the lamp takes over, and a planet has a sun of its own.</summary>
    private static void HideSunlight()
    {
        Shader.SetGlobalVector(ModelSun, Vector4.zero);
        Shader.SetGlobalVector(YoungSun, Vector4.zero);
    }

    private void UpdatePointedAt()
    {
        for (var i = 0; i < _orbits.Length; i++)
            _orbits[i].IsPointedAt = _planets[i] == _planetModel.PointedAt;
    }

    private void HangPoster(Transform poster)
    {
        _poster = poster;
        UpdateOrbits();
    }

    private void RemovePoster()
    {
        _poster = null;
        UpdateOrbits();
    }

    /// <summary>Something to read hangs between the planets, so no orbit may run through it.</summary>
    /// <param name="size">In metres, from the middle of the screen</param>
    public void HangScreen(Transform middle, Rect size)
    {
        _screen = (middle, size);
        UpdateOrbits();
    }

    public void RemoveScreen()
    {
        _screen = null;
        UpdateOrbits();
    }

    private void UpdateOrbits()
    {
        if (_screen is { } wide)
            _belt.KeepClear(wide.Middle.TransformPoint(wide.Size.center), Mathf.Max(wide.Size.width, wide.Size.height) / 2);
        else if (_poster != null)
            _belt.KeepClear(_poster.TransformPoint(Poster.center), PosterClear);
        else
            _belt.KeepClear(Vector3.zero, 0);

        foreach (var orbit in _orbits)
        {
            var isInTheWay = _poster != null && Crosses(orbit, _poster, Poster)
                || _screen is { } screen && Crosses(orbit, screen.Middle, screen.Size);
            orbit.IsInTheWay = isInTheWay;
        }
    }

    private bool Crosses(OrbitLine orbit, Transform poster, Rect size)
    {
        var eyes = poster.InverseTransformPoint(_playerRig.Camera.transform.position);
        for (var i = 0; i < OrbitSteps; i++)
        {
            var point = poster.InverseTransformPoint(orbit.PlaceAt(i / (float)OrbitSteps));
            // The player is on the side of -Z
            var depth = Mathf.InverseLerp(eyes.z, 0, point.z);
            if (depth is <= 0 or >= 1)
                continue;

            var onPoster = Vector3.LerpUnclamped(eyes, point, 1 / depth);
            if (size.Contains(onPoster))
                return true;
        }

        return false;
    }
}
