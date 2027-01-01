using System.Linq;
using UnityEngine;

/// <summary>
/// What happens when the player has put the sun in their room: the planets are born, the way it really went. The sun draws in
/// all light, while a cloud of dust comes into the room. Then it starts to shine, the dust falls together into a flat disk,
/// and in that disk the planets grow, one after the other, each with its own note. The player stands in the middle of it, and
/// the robot tells what they see. When everything happens is in BirthTimes. The second time it is a lot shorter.
/// </summary>
public class PlanetBirthView : MonoBehaviour
{
    /// <summary>In seconds. When the dust is gone, the stones between Mars and Jupiter turn out to be left.</summary>
    private const float LeftoversDuration = 1.9f;

    /// <summary>Where they are born, as seen from the player: behind the sun, and so many degrees to the right.</summary>
    private static readonly float[] BirthPlaces = { 0, 28, -30, 30, -26, 24, -20, 8 };

    /// <summary>In degrees. The far side is up, behind the sun, and the side of the player is down.</summary>
    private const float Slope = 19;

    // The size of the sun, where 1 is normal
    private const float SmallSun = .62f;
    private const float LargeSun = 1.55f;
    private const float FlashDuration = .14f;
    private const float SettleDuration = 1.8f;

    private const float ShineReach = 7;
    private const float ShineDuration = 1.6f;
    private const float ShineStrength = 1.7f;
    private const float FlareSize = 2.6f;
    private const float FlareDuration = 1.5f;
    private const float FlareStrength = 1.3f;

    /// <summary>Of the light that the sun gives to everything around it, where 1 is normal.</summary>
    private const float BrightestLight = 2.6f;
    private const float DimmestLight = .45f;

    // The hum of the sun goes up while it draws in the light, and ends in the F that all notes belong to
    private const float FirstPitch = .667f;
    private const float LastPitch = 1.335f;
    private const float HumVolume = .45f;
    private const float HumFade = .35f;
    /// <summary>In the end all planets sing together.</summary>
    private const float ChordVolume = .5f;

    // Who is born holds its note, so the chord gets fuller and louder, until all planets are in their place. Softer than the
    // music, that has the same notes
    private const float VoiceVolume = .3f;
    private const float VoiceAtBirth = .28f;
    private const float VoiceSwell = .5f;

    // The dust roars around, slower and slower
    private const float WindVolume = .35f;
    private const float FastWind = 1.35f;
    private const float SlowWind = .75f;
    /// <summary>In seconds. The recording begins softly.</summary>
    private const float WindStart = 5;
    private const float RumbleVolume = .55f;

    private const float BreathVibration = .14f;
    private const float ShineVibration = .8f;
    private const float ShineVibrationDuration = .35f;
    private const float BirthVibration = .35f;
    private const float BirthVibrationDuration = .05f;

    /// <summary>On the robot, at a metre from the sun.</summary>
    private const float YoungSunlight = 2.4f;

    [SerializeField, Tooltip("From the sun outwards")]
    private PlanetView[] _planets;

    [SerializeField, Tooltip("One for each planet, under the same orbit")]
    private AudioSource[] _notes;

    [SerializeField, Tooltip("The same, but a loop")]
    private AudioSource[] _voices;

    [SerializeField, Tooltip("All planets and their orbits")]
    private Transform _planetSpace;

    [SerializeField]
    private SolarSystemView _solarSystem;

    [SerializeField]
    private StarDustView _dust;

    [SerializeField, Tooltip("What gets smaller and larger")]
    private Transform _sun;

    [SerializeField]
    private Light _sunlight;

    [SerializeField, Tooltip("A loop, while the sun draws in the light")]
    private AudioSource _hum;

    [SerializeField, Tooltip("The sun starts to shine")]
    private AudioSource _boom;

    [SerializeField, Tooltip("A loop, while the dust goes around")]
    private AudioSource _wind;

    [SerializeField, Tooltip("For the other sounds")]
    private AudioSource _effects;

    [SerializeField, Tooltip("The dust comes into the room")]
    private AudioClip _dustSound;

    [SerializeField, Tooltip("It rolls on when the sun already shines")]
    private AudioClip _rumbleSound;

    [SerializeField, Tooltip("All planets are in their place")]
    private AudioClip _restSound;

    private PlanetOrbit[] _orbits;
    private Vector3 _sunSize;
    private float _sunlightStrength;
    private BirthTimes _times;
    /// <summary>In seconds after the sun starts to shine. Before that it is less than 0.</summary>
    private float _time;
    private float _turned;
    /// <summary>The disk goes up and down around this line, that goes from the left to the right of the player.</summary>
    private Vector3 _hinge;
    private bool _isRunning;

    private BotController _botController;
    private DialogController _dialogController;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SolarPlacementController _placementController;

    /// <summary>How much more light than normal there is on the robot, because the sun starts to shine.</summary>
    public float Flash { get; private set; }

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _dialogController = App.Get<DialogController>();
        _placementController = App.Get<SolarPlacementController>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _sunSize = _sun.localScale;
        _sunlightStrength = _sunlight.intensity;
        _orbits = _planets.Select((planet, i) => new PlanetOrbit(planet, _notes[i], _voices[i], i * 137)).ToArray();
        _dust.Prepare(_orbits);

        _placementModel.OnBirth += Begin;
        _playerStateModel.OnStateChanged += Leave;
    }

    private void OnDestroy()
    {
        _placementModel.OnBirth -= Begin;
        _playerStateModel.OnStateChanged -= Leave;
    }

    private void Begin(BirthTimes times)
    {
        _times = times;
        _time = -times.Breath;
        _turned = 0;
        _isRunning = true;

        // The planets are born behind the sun, where the player can see them
        var ahead = _solarSystem.transform.InverseTransformDirection(_playerRig.FlatDirectionTo(_solarSystem.transform.position));
        var angle = Mathf.Atan2(ahead.x, ahead.z);
        _hinge = Vector3.Cross(Vector3.up, ahead);
        _solarSystem.ShowPlanets();
        for (var i = 0; i < _orbits.Length; i++)
            _orbits[i].Begin(angle + BirthPlaces[i] * Mathf.Deg2Rad, times.Rounds[i], times.Births[i]);

        _hum.volume = 0;
        _hum.Play();
        _effects.PlayOneShot(_dustSound);
        _playerRig.Vibrate(BreathVibration, times.Breath);
        _botController.Marvel(_sun);
        _botController.Move(BotAnimation.Do_Huh);
        Show(0);
    }

    /// <summary>For a planet, for the kiosk, or to move the sun again.</summary>
    private void Leave(PlayerState state)
    {
        if (_isRunning && state != PlayerState.Space)
            Stop();
    }

    private void Stop()
    {
        _isRunning = false;
        _dust.Hide();
        _hum.Stop();
        _wind.Stop();
        _sun.localScale = _sunSize;
        _sunlight.intensity = _sunlightStrength;
        _solarSystem.Leftovers = 1;
        Flash = 0;
        Tilt(0);
        foreach (var orbit in _orbits)
        {
            orbit.Rest();
            orbit.Hold(0);
        }
    }

    private void Update()
    {
        if (!_isRunning)
            return;

        var before = _time;
        var step = Time.deltaTime * (_time < 0 ? 1 : _times.Pace);
        _time += step;
        Show(step);

        if (IsNow(0))
            StartToShine();
        for (var i = 0; i < _times.Lines.Length; i++)
        {
            if (IsNow(_times.Lines[i]))
                _dialogController.Talk(_placementModel.BirthDialogs[i]);
        }

        foreach (var orbit in _orbits.Where(orbit => IsNow(orbit.BornAt)))
            GiveBirth(orbit);
        if (IsNow(_times.Rest))
            ComeToRest();
        if (_time >= _times.End)
            Stop();

        bool IsNow(float moment) => before < moment && _time >= moment;
    }

    private void StartToShine()
    {
        _boom.Play();
        _effects.PlayOneShot(_rumbleSound, RumbleVolume);
        _wind.time = WindStart;
        _wind.Play();
        _playerRig.Vibrate(ShineVibration, ShineVibrationDuration);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
    }

    private void GiveBirth(PlanetOrbit orbit)
    {
        orbit.Sing(1);
        _playerRig.Vibrate(BirthVibration, BirthVibrationDuration);
        _botController.Marvel(orbit.Place);
    }

    private void ComeToRest()
    {
        foreach (var orbit in _orbits)
        {
            orbit.Rest();
            orbit.Sing(ChordVolume);
        }

        _effects.PlayOneShot(_restSound);
        _placementController.EndBirth();
    }

    // --- What it looks like at this moment ---

    private void Show(float deltaTime)
    {
        var fallen = Mathf.InverseLerp(-_times.Breath * .8f, _times.DiscReady, _time);
        var swept = Mathf.InverseLerp(_times.DiscReady, _times.Births[^1], _time);
        var settled = Mathf.InverseLerp(_times.SettleFrom, _times.Rest, _time);
        // Like a skater who pulls in their arms: the smaller the cloud gets, the faster it turns
        var spin = fallen * Mathf.Lerp(1, _times.Spin, fallen * (1 - swept));
        _turned -= PlanetOrbit.DustSpeed * spin * (1 - .6f * settled) * deltaTime;
        Tilt(Slope * (1 - Mathf.SmoothStep(0, 1, settled)));
        if (_time < _times.Rest)
        {
            var eyes = _playerRig.Camera.transform.position;
            foreach (var orbit in _orbits)
                orbit.Move(_time, _times.Rest, deltaTime, spin, eyes);
        }

        var dust = new Vector4(fallen, Mathf.InverseLerp(-_times.Breath, -_times.Breath * .35f, _time), swept,
            Mathf.InverseLerp(_times.Rest - .6f, _times.End, _time));
        _dust.Show(_orbits, dust, Shine(), _turned);
        ShowSun();
        _solarSystem.Leftovers = Mathf.InverseLerp(_times.End - LeftoversDuration, _times.End, _time);
        Hum();
        Roar();
        foreach (var orbit in _orbits)
            orbit.Hold(VoiceOf(orbit));
    }

    private void Tilt(float slope)
    {
        _planetSpace.localRotation = _dust.transform.localRotation = Quaternion.AngleAxis(-slope, _hinge);
    }

    private Vector4 Shine()
    {
        if (_time < 0)
            return Vector4.zero;

        var way = Mathf.Clamp01(_time / ShineDuration);
        var flare = Mathf.Clamp01(_time / FlareDuration);
        return new Vector4(ShineReach * way, ShineStrength * (1 - way), FlareSize * Mathf.Lerp(.35f, 1, Mathf.Sqrt(flare)),
            FlareStrength * (1 - flare) * (1 - flare) * Mathf.Clamp01(_time / FlashDuration));
    }

    private void ShowSun()
    {
        var breath = Mathf.SmoothStep(0, 1, 1 + _time / _times.Breath);
        var flash = Mathf.Clamp01(_time / FlashDuration);
        var settled = Mathf.Clamp01((_time - FlashDuration) / SettleDuration);
        // It gets small again, a bit too small, and then it is itself
        var spring = Mathf.Cos(settled * 5) * Mathf.Pow(1 - settled, 3);
        var size = _time < 0 ? Mathf.Lerp(1, SmallSun, breath)
            : _time < FlashDuration ? Mathf.Lerp(SmallSun, LargeSun, flash)
            : 1 + (LargeSun - 1) * spring;
        var light = _time < 0 ? Mathf.Lerp(1, DimmestLight, breath) : Mathf.Lerp(Mathf.Lerp(DimmestLight, BrightestLight, flash), 1, settled);
        _sun.localScale = _sunSize * size;
        _sunlight.intensity = _sunlightStrength * light;
        Flash = _time < 0 ? 0 : YoungSunlight * flash * (1 - settled);
    }

    private void Hum()
    {
        var breath = Mathf.Clamp01(1 + _time / _times.Breath);
        _hum.pitch = Mathf.Lerp(FirstPitch, LastPitch, breath * breath);
        _hum.volume = HumVolume * breath * Mathf.Clamp01(1 - _time / HumFade);
        if (_hum.volume <= 0 && _time > 0 && _hum.isPlaying)
            _hum.Stop();
    }

    private void Roar()
    {
        var calm = Mathf.InverseLerp(_times.DiscReady, _times.End, _time);
        _wind.pitch = Mathf.Lerp(FastWind, SlowWind, calm);
        _wind.volume = WindVolume * Mathf.InverseLerp(0, _times.DiscReady, _time) * (1 - calm);
    }

    /// <summary>How loud this planet holds its note. After the last chord all of them fade away.</summary>
    private float VoiceOf(PlanetOrbit orbit)
    {
        var born = Mathf.SmoothStep(0, 1, (_time - orbit.BornAt) / VoiceSwell);
        var way = Mathf.InverseLerp(orbit.BornAt, _times.Rest, _time);
        return VoiceVolume * born * Mathf.Lerp(VoiceAtBirth, 1, way * way) * Mathf.InverseLerp(_times.End, _times.Rest, _time);
    }
}
