using UnityEngine;

/// <summary>
/// The light that Juno takes a photo with: a thin upright sheet that turns along with it, like the light of a lighthouse. It
/// slides over everything close by, so the player sees it coming. It never flashes: it swells when it comes to them.
/// </summary>
[DefaultExecutionOrder(100)]
public class PhotoLightView : MonoBehaviour
{
    private const float FadeDuration = .6f;
    /// <summary>On what stands in the light.</summary>
    private const float Brightness = 1.15f;

    // In the air, as the player sees it from the side
    private const float SheetStrength = .30f;
    // The glow around the camera. The first number is what is left when the light goes somewhere else
    private const float LeastGlow = .22f;
    private const float MostGlow = .95f;
    /// <summary>In degrees from the player. Closer than this the glow swells.</summary>
    private const float SwellAngle = 13;
    /// <summary>In metres to the player, so the head of Juno is not in front of it.</summary>
    private const float GlowInFront = .1f;

    private static readonly int Light = Shader.PropertyToID("_PhotoLight");
    private static readonly int Beam = Shader.PropertyToID("_PhotoBeam");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField, Tooltip("The sheet in the air. It starts at the camera and goes to Z")]
    private Renderer _sheet;

    [SerializeField, Tooltip("Around the camera")]
    private Renderer _glow;

    [SerializeField]
    private AudioSource _switchSound;

    [SerializeField, Tooltip("As long as the light is on")]
    private AudioSource _hum;

    private PlayerRig _playerRig;
    private MaterialPropertyBlock _look;
    private float _humVolume;
    private Transform _eye;
    private Transform _camera;
    private bool _isOn;
    /// <summary>From 0 to 1.</summary>
    private float _strength;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _look = new MaterialPropertyBlock();
        _humVolume = _hum.volume;
        Show(0);
    }

    private void OnDestroy() => Shader.SetGlobalVector(Light, Vector4.zero);

    /// <param name="eye">Where the light comes from</param>
    /// <param name="spacecraft">Turns around with the light, which goes the way that this looks</param>
    public void TurnOn(Transform eye, Transform spacecraft)
    {
        _eye = eye;
        _camera = spacecraft;
        _isOn = true;
        _switchSound.Play();
        _hum.Play();
    }

    public void TurnOff() => _isOn = false;

    /// <summary>After Juno has turned.</summary>
    private void LateUpdate()
    {
        if (!_isOn && _strength <= 0)
            return;

        _strength = Mathf.MoveTowards(_strength, _isOn ? 1 : 0, Time.deltaTime / FadeDuration);
        Show(Mathf.SmoothStep(0, 1, _strength));
        if (_strength <= 0)
            _hum.Stop();
    }

    private void Show(float strength)
    {
        _sheet.enabled = strength > 0;
        _glow.enabled = strength > 0;
        _hum.volume = _humVolume * strength;
        if (_eye == null)
        {
            Shader.SetGlobalVector(Light, Vector4.zero);
            return;
        }

        var eye = _eye.position;
        var direction = Vector3.ProjectOnPlane(_camera.forward, Vector3.up).normalized;
        Shader.SetGlobalVector(Light, new Vector4(eye.x, eye.y, eye.z, strength * Brightness));
        Shader.SetGlobalVector(Beam, direction);
        transform.SetPositionAndRotation(eye, Quaternion.LookRotation(direction));
        SetStrength(_sheet, strength * SheetStrength);

        var toPlayer = _playerRig.Camera.transform.position - eye;
        var angle = Vector3.Angle(direction, Vector3.ProjectOnPlane(toPlayer, Vector3.up)) / SwellAngle;
        _glow.transform.SetPositionAndRotation(eye + toPlayer.normalized * GlowInFront, Quaternion.LookRotation(-toPlayer));
        SetStrength(_glow, strength * Mathf.Lerp(LeastGlow, MostGlow, Mathf.Exp(-angle * angle)));
    }

    private void SetStrength(Renderer thing, float strength)
    {
        _look.SetFloat(Strength, strength);
        thing.SetPropertyBlock(_look);
    }
}
