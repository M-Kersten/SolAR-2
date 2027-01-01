using UnityEngine;

/// <summary>
/// A lantern to hold in a hand. While the lanterns of the deck are out, it lights the deck, the robot and everything on the rail in their place.
/// </summary>
[DefaultExecutionOrder(190)]
public class HandLampView : MonoBehaviour
{
    // In seconds
    private const float LightsIn = .45f;
    private const float GoesOutIn = .3f;
    /// <summary>A flame that starts is brighter for a moment.</summary>
    private const float Flare = .5f;
    private const float FlareFade = 5;

    // How restless the flame is: two waves that never fit
    private const float SlowFlicker = .07f;
    private const float SlowFlickerSpeed = 6.7f;
    private const float FastFlicker = .04f;
    private const float FastFlickerSpeed = 12.1f;

    private static readonly int Lit = Shader.PropertyToID("_Lit");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Lanterns = Shader.PropertyToID("_Lanterns");
    private static readonly int LanternsAtX = Shader.PropertyToID("_LanternsAtX");
    private static readonly int LanternsAtY = Shader.PropertyToID("_LanternsAtY");
    private static readonly int LanternsAtZ = Shader.PropertyToID("_LanternsAtZ");

    [SerializeField, Tooltip("The middle of the flame")]
    private Transform _flame;

    [SerializeField]
    private Renderer _glass;

    [SerializeField, Tooltip("Turns to the player")]
    private Renderer _glow;

    [SerializeField, Tooltip("On what is around it. 1 is one lantern of the deck")]
    private float _brightness = 1.7f;

    [SerializeField, Tooltip("Not too close to the flame, or that is only white")]
    private float _brightnessOfGlow = .8f;

    [SerializeField]
    private AudioSource _switchSound;

    private PlayerRig _playerRig;
    private Material _glassSkin;
    private Material _glowSkin;
    private float _burning;
    private bool _isLit;
    private bool _hasLanterns;

    /// <summary>From 0 to 1, and a bit more when it starts.</summary>
    public float Light { get; private set; }
    /// <summary>In the world.</summary>
    public Vector3 Flame => _flame.position;
    /// <summary>The lanterns of the deck are out, so this is the only light.</summary>
    public bool IsAlone { get; set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _glassSkin = _glass.material;
        _glowSkin = _glow.material;
        Show();
    }

    private void OnDisable()
    {
        Light = 0;
        LeaveLanterns();
    }

    private void OnDestroy()
    {
        Destroy(_glassSkin);
        Destroy(_glowSkin);
    }

    public void Switch(bool isLit)
    {
        if (_isLit == isLit)
            return;

        _isLit = isLit;
        _burning = 0;
        _switchSound.Play();
    }

    /// <summary>At once, and without a sound.</summary>
    public void Restore(bool isLit)
    {
        _isLit = isLit;
        _burning = LightsIn + 1;
        Light = isLit ? 1 : 0;
        Show();
    }

    private void LateUpdate()
    {
        _burning += Time.deltaTime;
        if (_isLit)
        {
            var flicker = SlowFlicker * Mathf.Sin(Time.time * SlowFlickerSpeed) + FastFlicker * Mathf.Sin(Time.time * FastFlickerSpeed + 2);
            Light = Mathf.Min(1, _burning / LightsIn) * (1 + Flare * Mathf.Exp(-FlareFade * _burning)) * (1 + flicker);
        }
        else
            Light = Mathf.MoveTowards(Light, 0, Time.deltaTime / GoesOutIn);

        Show();
        if (IsAlone && Light > 0)
            TakeLanterns();
        else
            LeaveLanterns();
    }

    private void Show()
    {
        _glassSkin.SetFloat(Lit, Light);
        _glowSkin.SetFloat(Strength, Light * _brightnessOfGlow);
        _glow.enabled = Light > 0;
        if (_glow.enabled)
            _glow.transform.rotation = Quaternion.LookRotation(_glow.transform.position - _playerRig.Camera.transform.position);
    }

    /// <summary>
    /// Everything on a deck knows how to catch the light of its four lanterns. While those are out, all four are in this one. That also puts a faint
    /// reflection in their glass.
    /// </summary>
    private void TakeLanterns()
    {
        _hasLanterns = true;
        var flame = _flame.position;
        Shader.SetGlobalVector(Lanterns, Vector4.one * (_brightness * Light / 4));
        Shader.SetGlobalVector(LanternsAtX, Vector4.one * flame.x);
        Shader.SetGlobalFloat(LanternsAtY, flame.y);
        Shader.SetGlobalVector(LanternsAtZ, Vector4.one * flame.z);
    }

    /// <summary>When the lanterns of the deck burn again, DeckLightView tells everybody where they are.</summary>
    private void LeaveLanterns()
    {
        if (!_hasLanterns)
            return;

        _hasLanterns = false;
        Shader.SetGlobalVector(Lanterns, Vector4.zero);
    }
}
