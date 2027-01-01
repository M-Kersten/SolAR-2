using DG.Tweening;
using UnityEngine;

/// <summary>
/// The light of the lamp in the kiosk. It gets brighter, takes a breath, flies out past the player and becomes the sun in the
/// middle of the room. On its way it lights the kiosk, which is already dark.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class SunriseView : MonoBehaviour
{
    private const float FlightDuration = 2.1f;
    private const float FlashDuration = .5f;
    // First out of the lamp, for this part of the way to the player. Then a loop between the player and its spot, where the
    // kiosk still is.
    private const float OutOfLamp = .34f;
    private const float LoopHeight = .3f;
    private const float LoopDistance = .5f;
    private const float LoopSize = .3f;

    private const float LampSize = .5f;
    // The breath before it goes: it pulls back, gets smaller and trembles. In seconds and metres
    private const float BreathDuration = .2f;
    private const float BreathSize = .4f;
    private const float PullBack = .024f;
    private const float TrembleSize = .004f;
    private const float TrembleSpeed = 11;
    // The faster it goes, the longer it is
    private const float Stretch = .16f;
    private const float MostStretch = 1.6f;
    private const float StretchSpeed = 12;
    private const float FlashSize = 5;
    private const float Flicker = .07f;
    private const float FlickerSpeed = 17;
    private const float VibrationStrength = .45f;
    private const float VibrationDuration = .22f;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField, Tooltip("Flat, so it turns to the player")]
    private Transform _ball;

    [SerializeField, Tooltip("A soft spot of light")]
    private Renderer _glow;

    [SerializeField, Tooltip("The white spot in the middle of that")]
    private Renderer _core;

    [SerializeField, Tooltip("Sparks that stay behind on the way")]
    private ParticleSystem _trail;

    [SerializeField, Tooltip("Sparks that fly to all sides when the sun rises")]
    private ParticleSystem _burst;

    [SerializeField]
    private AudioClip _flySound;

    [SerializeField]
    private AudioClip _riseSound;

    private AudioSource _audioSource;
    private Material _glowMaterial;
    private Material _coreMaterial;
    private float _size;
    private Vector3 _lastPlace;
    private Vector3 _speed;
    private Sequence _flight;

    private KioskController _kioskController;
    private KioskModel _kioskModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        // Asking for them only at the end would make new ones
        _glowMaterial = _glow.material;
        _coreMaterial = _core.material;
        _kioskController = App.Get<KioskController>();
        _kioskModel = App.Get<KioskModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _kioskModel.OnSunrise += Fly;
        _playerStateModel.OnStateChanged += OnStateChanged;
        Show(false);
    }

    private void OnDestroy()
    {
        _kioskModel.OnSunrise -= Fly;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        Destroy(_glowMaterial);
        Destroy(_coreMaterial);
    }

    /// <summary>Back at the kiosk before the sun was there, or already on a planet while the last sparks still fly.</summary>
    private void OnStateChanged(PlayerState state)
    {
        if (state == PlayerState.Placing)
            return;

        _flight.Kill();
        _trail.Clear();
        _burst.Clear();
        Show(false);
    }

    private void Show(bool isVisible)
    {
        _glow.enabled = isVisible;
        _core.enabled = isVisible;
        if (!isVisible)
            _trail.Stop();
    }

    private void Fly()
    {
        var lamp = _kioskModel.Lamp.position;
        var spot = _placementModel.Spot;
        var eyes = _playerRig.Camera.transform.position;
        var ahead = _playerRig.FlatDirectionTo(spot);
        var right = Vector3.Cross(Vector3.up, ahead);
        var loop = spot + Vector3.up * LoopHeight - ahead * LoopDistance;
        var way = new[]
        {
            Vector3.Lerp(lamp, eyes, OutOfLamp),
            loop + right * LoopSize,
            loop + Vector3.up * LoopSize * .7f,
            loop - right * LoopSize * .6f,
            spot
        };

        transform.position = _lastPlace = lamp;
        _speed = Vector3.zero;
        _placementModel.Light = transform;
        SetStrength(1);
        Show(true);

        _flight = DOTween.Sequence()
            .Append(DOVirtual.Float(0, LampSize, KioskModel.LampDuration - BreathDuration, size => _size = size).SetEase(Ease.InQuad))
            .Append(DOVirtual.Float(0, 1, BreathDuration, time =>
            {
                _size = Mathf.Lerp(LampSize, BreathSize, time);
                var tremble = Vector3.up * (TrembleSize * time * Mathf.Sin(2 * Mathf.PI * TrembleSpeed * Time.time));
                transform.position = lamp + (lamp - eyes).normalized * (PullBack * time) + tremble;
            }).SetEase(Ease.OutQuad))
            .AppendCallback(() =>
            {
                _trail.Play();
                _audioSource.PlayOneShot(_flySound);
            })
            .Append(transform.DOPath(way, FlightDuration, PathType.CatmullRom).SetEaseCarry())
            .Join(DOVirtual.Float(BreathSize, 1, FlightDuration, size => _size = size))
            .AppendCallback(Rise)
            .Append(DOVirtual.Float(1, 0, FlashDuration, SetStrength).SetEase(Ease.OutQuad))
            .Join(DOVirtual.Float(1, FlashSize, FlashDuration, size => _size = size).SetEase(Ease.OutCubic))
            .AppendCallback(() => Show(false))
            .SetLink(gameObject);
    }

    private void Rise()
    {
        _trail.Stop();
        _burst.Play();
        _audioSource.PlayOneShot(_riseSound);
        _playerRig.Vibrate(VibrationStrength, VibrationDuration);
        _kioskController.RiseSun();
    }

    private void SetStrength(float strength)
    {
        _glowMaterial.SetFloat(Strength, strength);
        _coreMaterial.SetFloat(Strength, strength);
    }

    private void LateUpdate()
    {
        if (!_glow.enabled)
            return;

        var fromPlayer = transform.position - _playerRig.Camera.transform.position;
        if (Time.deltaTime > 0)
        {
            _speed = Vector3.Lerp(_speed, (transform.position - _lastPlace) / Time.deltaTime, Smoothing.Step(StretchSpeed));
            _lastPlace = transform.position;
        }

        // Only the part across the view: what comes at the player looks round
        var across = Vector3.ProjectOnPlane(_speed, fromPlayer.normalized);
        var up = across.magnitude > .01f ? across : Vector3.up;
        var stretch = Mathf.Min(MostStretch, 1 + Stretch * across.magnitude);
        var size = _size * (1 + Flicker * Mathf.Sin(Time.time * FlickerSpeed));
        _ball.rotation = Quaternion.LookRotation(fromPlayer, up);
        _ball.localScale = new Vector3(size / Mathf.Sqrt(stretch), size * stretch, size);
    }
}
