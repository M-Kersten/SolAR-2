using System;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.ARFoundation;

/// <summary>
/// Shows the player's own room, or the sky of a planet. The headset draws the room behind every pixel that the camera leaves
/// transparent. With the solar system in it the room is a bit darker, because the sun, its glow and the orbits hardly show
/// in front of a white wall.
/// </summary>
[RequireComponent(typeof(Camera), typeof(ARCameraManager))]
public class PassthroughView : MonoBehaviour
{
    private const float DuskDuration = 1.3f;
    private const float DawnDuration = 2;
    // In radians. It starts before the sun and ends behind the player, so that it is nowhere to be seen
    private const float WaveStart = -.4f;
    private const float WaveEnd = Mathf.PI + .4f;
    private const float WaveBrightness = 2;
    // The same light again when the planets are born, but faster. For a moment the player sees their whole room in it
    private const float ShineDuration = 1.9f;
    private const float ShineBrightness = 1.6f;
    private const float ShineClearness = .95f;
    /// <summary>The walls stay light for a moment behind it: how much of the dark is there then, from 0 to 1.</summary>
    private const float Afterglow = .35f;
    private const float LightsOnDuration = 3;
    // A trip starts in the dark, and after a trip the planets are there before the room is. In seconds, the second one from
    // the moment that the black goes away
    private const float LeavingDuration = 1.2f;
    private const float ReturnDelay = .4f;

    private static readonly int RoomSun = Shader.PropertyToID("_RoomSun");
    private static readonly int RoomDark = Shader.PropertyToID("_RoomDark");
    private static readonly int RoomWave = Shader.PropertyToID("_RoomWave");
    private static readonly int RoomGlow = Shader.PropertyToID("_RoomGlow");

    [SerializeField, Tooltip("States that show the real room. Every other state shows the skybox")]
    private PlayerState[] _passthroughStates = { PlayerState.Intro, PlayerState.Placing, PlayerState.Space };

    [Header("The room with the solar system in it")]
    [SerializeField, Range(0, 1), Tooltip("How much of the room is hidden around the sun")]
    private float _darkness = .32f;

    [SerializeField, Range(0, 1), Tooltip("How much of the room is hidden to the sides and behind the player")]
    private float _darknessAround = .52f;

    [SerializeField, Range(0, 1), Tooltip("How much more is hidden just before the sun rises")]
    private float _darknessBeforeSunrise = .72f;

    [SerializeField, Range(0, 1), Tooltip("How much of the room is hidden while the planets are born, because dust gives little light")]
    private float _darknessAtBirth = .95f;

    [SerializeField, Range(0, 1), Tooltip("How much more is hidden just before the sun starts to shine")]
    private float _darknessBeforeBirth = .6f;

    [SerializeField, Range(0, 1), Tooltip("How much of the room is hidden when the player leaves for a planet, and when they come back")]
    private float _darknessOfTrip = .97f;

    [SerializeField, Tooltip("Sunlight on the walls behind the sun")]
    private Color _glow = new(.13f, .07f, .025f);

    private Camera _camera;
    private ARCameraManager _cameraManager;
    private FaderModel _faderModel;
    private KioskModel _kioskModel;
    private PlacementModel _placementModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private bool _isBeforeSunrise;
    private bool _isBirth;
    private bool _isOnPlanet;
    /// <summary>The player comes back from a planet, and it is still black.</summary>
    private bool _isBack;
    /// <summary>From 0 to 1: how much of the dark for the birth of the planets, or for a trip, is there.</summary>
    private float _night;
    /// <summary>How dark that is.</summary>
    private float _darkest;
    private Tween _change;

    private void Awake()
    {
        _camera = GetComponent<Camera>();
        _cameraManager = GetComponent<ARCameraManager>();
        _faderModel = App.Get<FaderModel>();
        _kioskModel = App.Get<KioskModel>();
        _placementModel = App.Get<PlacementModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _kioskModel.OnSunrise += TurnDark;
        _placementModel.OnBirth += FollowBirth;
        _planetModel.OnLeaving += Leave;
        _playerStateModel.OnStateChanged += Apply;
        _faderModel.OnReveal += Return;
        Apply(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _kioskModel.OnSunrise -= TurnDark;
        _placementModel.OnBirth -= FollowBirth;
        _planetModel.OnLeaving -= Leave;
        _playerStateModel.OnStateChanged -= Apply;
        _faderModel.OnReveal -= Return;
    }

    private void Apply(PlayerState state)
    {
        _cameraManager.enabled = Array.IndexOf(_passthroughStates, state) >= 0;
        _camera.backgroundColor = Color.clear;
        // At the kiosk the room is as it is. Then there is no light to draw, which saves the headset some work.
        _camera.clearFlags = state == PlayerState.Intro ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox;

        _change.Kill();
        // Then it was as dark as it gets, and otherwise the player left in the middle of it
        var isBorn = state == PlayerState.Space && _isBirth;
        var isBack = state == PlayerState.Space && _isOnPlanet;
        _night = isBorn ? _night : isBack ? 1 : 0;
        _darkest = isBack ? _darknessOfTrip : _darknessAtBirth;
        if (state == PlayerState.Placing && _isBeforeSunrise)
            _change = DOVirtual.Float(0, 1, DawnDuration, Dawn).SetEase(Ease.InSine).SetLink(gameObject);
        else if (isBorn)
            TurnLightsOn(0);
        else if (isBack)
            SetNight(1);
        else
            Dawn(1);

        _isBeforeSunrise = false;
        _isBirth = false;
        _isBack = isBack;
        _isOnPlanet = state == PlayerState.Surface;
    }

    /// <summary>The planets are ready and the black goes away. That can take longer than usual.</summary>
    private void Return()
    {
        if (_isBack)
            TurnLightsOn(ReturnDelay);

        _isBack = false;
    }

    /// <summary>The kiosk has only one light left, and that is going to be the sun.</summary>
    private void TurnDark()
    {
        _isBeforeSunrise = true;
        _change.Kill();
        // What is left from the last time would show for one frame
        Dusk(0);
        _camera.clearFlags = CameraClearFlags.Skybox;
        _change = DOVirtual.Float(0, 1, DuskDuration, Dusk).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    private void Dusk(float time)
    {
        SetLight(time, _darknessBeforeSunrise * time, WaveStart, 0);
    }

    /// <summary>The light of the sun goes through the whole room, and that is light again behind it.</summary>
    private void Dawn(float time)
    {
        SetLight(1, time < 1 ? _darknessBeforeSunrise : 0, Mathf.Lerp(WaveStart, WaveEnd, time), WaveBrightness * (1 - time));
    }

    /// <summary>The sun draws in the light of the room, and gives it back all at once.</summary>
    private void FollowBirth(BirthTimes times)
    {
        _isBirth = true;
        _change.Kill();
        _change = DOTween.Sequence()
            .Append(DOVirtual.Float(0, 1, times.Breath, DrawIn).SetEase(Ease.InOutSine))
            .Append(DOVirtual.Float(0, 1, ShineDuration, Shine).SetEase(Ease.OutSine))
            .SetLink(gameObject);
    }

    private void DrawIn(float time)
    {
        _night = time;
        SetLight(1, _darknessBeforeBirth * time, WaveStart, 0);
    }

    private void Shine(float time)
    {
        _night = Mathf.Lerp(Afterglow, 1, time * time);
        var strength = 1 - time * time;
        SetLight(1, _darknessBeforeBirth, Mathf.Lerp(WaveStart, WaveEnd, time), ShineBrightness * strength, ShineClearness * strength);
    }

    private void TurnLightsOn(float delay)
    {
        SetNight(_night);
        _change = DOVirtual.Float(_night, 0, LightsOnDuration, SetNight).SetDelay(delay).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    /// <summary>The player goes to a planet, and that is easier to believe when their own room is hard to see.</summary>
    private void Leave()
    {
        _darkest = _darknessOfTrip;
        _change.Kill();
        _change = DOVirtual.Float(_night, 1, LeavingDuration, SetNight).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    private void SetNight(float night)
    {
        _night = night;
        SetLight(1, 0, WaveEnd, 0);
    }

    private void SetLight(float amount, float darknessBefore, float wave, float waveStrength, float waveClearness = 0)
    {
        var ahead = Mathf.Lerp(_darkness * amount, _darkest, _night);
        var around = Mathf.Lerp(_darknessAround * amount, _darkest, _night);
        Shader.SetGlobalVector(RoomDark, new Vector4(ahead, around, darknessBefore));
        Shader.SetGlobalVector(RoomWave, new Vector4(wave, waveStrength, waveClearness));
        Shader.SetGlobalVector(RoomGlow, _glow * amount);
    }

    private void LateUpdate()
    {
        if (_placementModel.Light != null)
            Shader.SetGlobalVector(RoomSun, (_placementModel.Light.position - transform.position).normalized);
    }
}
