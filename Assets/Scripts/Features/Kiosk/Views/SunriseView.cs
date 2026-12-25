using DG.Tweening;
using UnityEngine;

/// <summary>
/// The light of the lamp in the kiosk. It gets brighter, flies out past the player and becomes the sun in the middle of the
/// room. On its way it lights the kiosk, which is already dark.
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

        transform.position = lamp;
        _placementModel.Light = transform;
        SetStrength(1);
        Show(true);

        _flight = DOTween.Sequence()
            .Append(DOVirtual.Float(0, LampSize, KioskModel.LampDuration, size => _size = size).SetEase(Ease.InQuad))
            .AppendCallback(() =>
            {
                _trail.Play();
                _audioSource.PlayOneShot(_flySound);
            })
            .Append(transform.DOPath(way, FlightDuration, PathType.CatmullRom).SetEase(Ease.InOutSine))
            .Join(DOVirtual.Float(LampSize, 1, FlightDuration, size => _size = size))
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
        _ball.rotation = Quaternion.LookRotation(fromPlayer);
        _ball.localScale = Vector3.one * (_size * (1 + Flicker * Mathf.Sin(Time.time * FlickerSpeed)));
    }
}
