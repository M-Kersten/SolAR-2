using UnityEngine;

/// <summary>
/// The light on the lookout deck: from the sky and the clouds around it, and from its own lanterns when it is dark. The lanterns are
/// one mesh, and a shader that gets light from them knows where they are (see LanternLight.hlsl).
/// </summary>
public class DeckLightView : MonoBehaviour
{
    // In seconds. Somebody goes around the deck and lights them one by one, first the ones that the player sees
    private static readonly Vector4 LitAfter = new(.96f, .64f, 0, .32f);
    private const float LightingTime = .25f;
    private const float PuttingOutTime = .3f;
    /// <summary>A flame that starts is so much brighter, and that is over after half a second.</summary>
    private const float Flare = .6f;
    private const float FlareFade = 6;

    // How restless the flames are: two waves that never fit, in parts of their light and per second. More in the wind
    private const float SlowFlicker = .06f;
    private const float SlowFlickerSpeed = 7.1f;
    private const float FastFlicker = .04f;
    private const float FastFlickerSpeed = 11.3f;
    private const float FlickerInWind = 2.2f;
    /// <summary>In seconds: their light is on the painted ground too, and that comes back slower than it goes.</summary>
    private const float PaintingBackTime = 1.6f;

    // The rings to carry the lanterns. In degrees and degrees per second
    private static readonly Vector4 RingsAtRest = new(24, -31, -27, 21);
    private const float RingSwing = 20;
    private const float RingDamping = .13f;
    private const float RingPush = 420;
    private const float RingTremble = 2;

    private static readonly int SkyColor = Shader.PropertyToID("_SkyColor");
    private static readonly int GroundColor = Shader.PropertyToID("_GroundColor");
    private static readonly int Lanterns = Shader.PropertyToID("_Lanterns");
    private static readonly int LanternsOut = Shader.PropertyToID("_LanternsOut");
    private static readonly int LanternRings = Shader.PropertyToID("_LanternRings");
    private static readonly int LanternWind = Shader.PropertyToID("_LanternWind");
    private static readonly int ToDeck = Shader.PropertyToID("_ToDeck");
    private static readonly int LanternsAtX = Shader.PropertyToID("_LanternsAtX");
    private static readonly int LanternsAtY = Shader.PropertyToID("_LanternsAtY");
    private static readonly int LanternsAtZ = Shader.PropertyToID("_LanternsAtZ");

    // The middles of the flames on the deck, in metres. The same as in LanternLight.hlsl
    private const float FromMiddle = 1.0536f;
    private const float FlameHeight = .902f;

    [SerializeField, Tooltip("The parts of the deck")]
    private Renderer[] _deck;

    [SerializeField, Tooltip("The light around the lanterns")]
    private Renderer _glow;

    [SerializeField, Range(0, 1), Tooltip("How much light there is on the deck in the middle of a cloud, from all sides")]
    private float _lightInClouds = .42f;

    private readonly Spring _rings = new(RingSwing, RingDamping);
    private MaterialPropertyBlock _deckProperties;
    /// <summary>On the deck. The length is from 0 to 1.</summary>
    private Vector3 _wind;
    private float _cover;
    private float _lit;
    /// <summary>In seconds, since the first lantern was lit.</summary>
    private float _burning;
    private bool _isDark;
    private bool _areBlownOut;
    /// <summary>How much of their light is gone from the painting, from 0 to 1.</summary>
    private float _missing;

    private void Awake()
    {
        _deckProperties = new MaterialPropertyBlock();
        PutOut();
        TurnRings();
    }

    private void OnDisable()
    {
        PutOut();
        ShowMissing(0);
    }

    private void Update()
    {
        MoveRings();

        var wasLit = _lit > 0;
        var isBurning = _isDark && !_areBlownOut;
        _lit = Mathf.MoveTowards(_lit, isBurning ? 1 : 0, isBurning ? 1 : Time.deltaTime / PuttingOutTime);
        var missing = _isDark && _areBlownOut ? 1 : 0;
        if (_missing != missing)
            ShowMissing(Mathf.MoveTowards(_missing, missing, Time.deltaTime / (missing > 0 ? PuttingOutTime : PaintingBackTime)));
        if (_lit > 0)
            Burn();
        else if (wasLit)
            PutOut();
    }

    /// <summary>From all sides, in the middle of a cloud with this color.</summary>
    public Color LightIn(Color cloudColor) => (cloudColor.linear * _lightInClouds).gamma;

    /// <param name="stop">Where the deck is</param>
    /// <param name="cloudColor">Of the clouds that it sails through</param>
    /// <param name="cover">How thick those are: 0 = nothing, 1 = nothing else to see</param>
    public void Show(PaintedStopView stop, Color cloudColor, float cover)
    {
        _isDark = stop.IsDark;
        _cover = cover;
        var inClouds = LightIn(cloudColor);
        // Lanterns shine in the clouds too
        var least = stop.IsDark ? 1 : 0;
        _deckProperties.SetColor(SkyColor, Color.Lerp(stop.FromAbove, inClouds + stop.FromAbove * least, cover));
        _deckProperties.SetColor(GroundColor, Color.Lerp(stop.FromBelow, inClouds + stop.FromBelow * least, cover));
        foreach (var part in _deck)
            part.SetPropertyBlock(_deckProperties);
    }

    /// <param name="wind">In the world: where the clouds go, 1 metre long when the deck sails as fast as it can</param>
    public void Blow(Vector3 wind) => _wind = transform.InverseTransformDirection(wind);

    /// <summary>The deck starts to sail, or it touches the ground. The deck itself never shakes, only what hangs loose on it.</summary>
    public void Shake() => _rings.Push(new Vector3(RingPush, -RingPush * .8f, RingPush * .9f));

    /// <summary>A wind that is too strong for the lanterns. They light up again one by one when it is over.</summary>
    public void BlowOut(bool areOut) => _areBlownOut = areOut;

    // --- Flames ---

    private void Burn()
    {
        _burning += Time.deltaTime;
        var restless = 1 + FlickerInWind * _wind.magnitude;
        var light = Vector4.zero;
        for (var i = 0; i < 4; i++)
        {
            var burning = _burning - LitAfter[i];
            if (burning <= 0)
                continue;

            var flicker = SlowFlicker * Mathf.Sin(Time.time * SlowFlickerSpeed + 2.4f * i)
                + FastFlicker * Mathf.Sin(Time.time * FastFlickerSpeed + 5.1f * i);
            var start = Mathf.Min(1, burning / LightingTime) * (1 + Flare * Mathf.Exp(-FlareFade * burning));
            light[i] = _lit * start * (1 + restless * flicker);
        }

        Shader.SetGlobalVector(Lanterns, light);
        Shader.SetGlobalVector(LanternWind, new Vector4(_wind.x, _wind.y, _wind.z, _cover));
        Shader.SetGlobalMatrix(ToDeck, transform.worldToLocalMatrix);
        var x = Vector4.zero;
        var z = Vector4.zero;
        for (var i = 0; i < 4; i++)
        {
            var flame = new Vector3(i % 2 == 0 ? -FromMiddle : FromMiddle, FlameHeight, i < 2 ? -FromMiddle : FromMiddle);
            flame = transform.TransformPoint(flame);
            x[i] = flame.x;
            z[i] = flame.z;
            Shader.SetGlobalFloat(LanternsAtY, flame.y);
        }

        Shader.SetGlobalVector(LanternsAtX, x);
        Shader.SetGlobalVector(LanternsAtZ, z);
        _glow.enabled = true;
    }

    private void PutOut()
    {
        _lit = _burning = 0;
        _glow.enabled = false;
        Shader.SetGlobalVector(Lanterns, Vector4.zero);
    }

    private void ShowMissing(float amount)
    {
        _missing = amount;
        Shader.SetGlobalFloat(LanternsOut, amount);
    }

    // --- Rings ---

    private void MoveRings()
    {
        // They only tremble while the deck sails, or for as long as a push lasts
        if (_wind == Vector3.zero && _rings.Speed.sqrMagnitude < .01f && _rings.Value.sqrMagnitude < .01f)
            return;

        _rings.Move(Vector3.zero, Mathf.Min(Time.deltaTime, Time.maximumDeltaTime));
        TurnRings();
    }

    private void TurnRings()
    {
        var swing = _rings.Value;
        var tremble = RingTremble * _wind.magnitude;
        var time = Time.time * SlowFlickerSpeed;
        var angles = RingsAtRest + new Vector4(
            swing.x + tremble * Mathf.Sin(time),
            swing.y + tremble * Mathf.Sin(time * 1.13f + 2),
            swing.z + tremble * Mathf.Sin(time * .91f + 4),
            tremble * Mathf.Sin(time * 1.07f + 1) - swing.x);
        Shader.SetGlobalVector(LanternRings, angles * Mathf.Deg2Rad);
    }
}
