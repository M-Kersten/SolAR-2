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

    [SerializeField, Tooltip("Sunlight on the walls behind the sun")]
    private Color _glow = new(.13f, .07f, .025f);

    private Camera _camera;
    private ARCameraManager _cameraManager;
    private KioskModel _kioskModel;
    private PlacementModel _placementModel;
    private PlayerStateModel _playerStateModel;
    private bool _isBeforeSunrise;
    private Tween _change;

    private void Awake()
    {
        _camera = GetComponent<Camera>();
        _cameraManager = GetComponent<ARCameraManager>();
        _kioskModel = App.Get<KioskModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _kioskModel.OnSunrise += TurnDark;
        _playerStateModel.OnStateChanged += Apply;
        Apply(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _kioskModel.OnSunrise -= TurnDark;
        _playerStateModel.OnStateChanged -= Apply;
    }

    private void Apply(PlayerState state)
    {
        _cameraManager.enabled = Array.IndexOf(_passthroughStates, state) >= 0;
        _camera.backgroundColor = Color.clear;
        // At the kiosk the room is as it is. Then there is no light to draw, which saves the headset some work.
        _camera.clearFlags = state == PlayerState.Intro ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox;

        _change.Kill();
        if (state == PlayerState.Placing && _isBeforeSunrise)
            _change = DOVirtual.Float(0, 1, DawnDuration, Dawn).SetEase(Ease.InSine).SetLink(gameObject);
        else
            Dawn(1);

        _isBeforeSunrise = false;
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

    private void SetLight(float amount, float darknessBefore, float wave, float waveStrength)
    {
        Shader.SetGlobalVector(RoomDark, new Vector4(_darkness * amount, _darknessAround * amount, darknessBefore));
        Shader.SetGlobalVector(RoomWave, new Vector4(wave, waveStrength));
        Shader.SetGlobalVector(RoomGlow, _glow * amount);
    }

    private void LateUpdate()
    {
        if (_placementModel.Light != null)
            Shader.SetGlobalVector(RoomSun, (_placementModel.Light.position - transform.position).normalized);
    }
}
