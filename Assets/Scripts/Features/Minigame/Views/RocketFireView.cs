using UnityEngine;

/// <summary>
/// The fire of the rocket, and the light that it throws on everything: the painted land and sky, the rocket itself, the smoke, the deck
/// and the robot. Under the platform the fire can only go to one side, through the pit, so first the player sees a river of
/// fire on the left. The higher the rocket gets, the further its light comes, and the weaker it is. In the end the fire is a star.
/// It grows slowly and never flashes.
/// </summary>
[DefaultExecutionOrder(10)]
public class RocketFireView : MonoBehaviour
{
    // In metres
    private const float FlameLength = 46;
    private const float ShortestFlame = 5;
    private const float GlowSize = 26;
    private const float SideGlowSize = 9;
    /// <summary>From the engines to the brightest part of the flame.</summary>
    private const float MiddleOfFlame = 6;
    /// <summary>High in the sky there is less air around the fire, so it gets wider. This high above its pad it is twice as wide.</summary>
    private const float TwiceAsWideAt = 420;

    // The river of fire through the pit
    private const float RiverLength = 58;
    private const float RiverStart = .35f;
    /// <summary>From this height above its pad the rocket doesn't blow into the pit any more.</summary>
    private const float RiverUntil = 26;

    // What comes back up through the hole in the platform, around the tail of the rocket
    private const float LicksLength = 9;
    /// <summary>The same for those.</summary>
    private const float LicksUntil = 11;

    // The light gets weaker with the distance, but not as fast as in real life. Eyes get used to the dark too
    private const float LaunchDistance = 36;
    private const float FallOff = 1.1f;

    /// <summary>Of the four layers of light on the land: how high the fire was when that was painted, in metres from the eyes of
    /// the player. Between two of them the light goes over from one to the other.</summary>
    private static readonly float[] LayerHeights = { -13, 1, 60, 640 };

    private const float LandLight = 1.3f;
    /// <summary>While the fire is still in the pit, the clouds and the smoke above it throw its light back on the land. As much
    /// as this of each of the four layers.</summary>
    private static readonly Vector4 FromTheClouds = new(0, .5f, .34f, 0);
    private const float RobotLight = .42f;
    private const float DeckLight = 2.1f;
    private const float SmokeLight = 2.8f;
    private const float OwnLightInTheAir = .8f;
    private const float OwnLightSpeed = 1.5f;

    // The air around the fire: that shines before the fire itself comes out from under the platform
    private const float SkyLight = 1.05f;
    private const float SkyLightOnPad = .5f;
    private const float AbovePlatformAt = 12;

    /// <summary>In degrees. A fire this high above the horizon makes shadows on the deck.</summary>
    private const float ShadowsFrom = 6;

    // In seconds: the moon has no chance beside a fire like that
    private const float MoonGoneAfter = 1.5f;
    private const float MoonBackAfter = 5;

    /// <summary>How restless the fire is. More than this looks like a flash.</summary>
    private const float Flicker = .05f;
    private const float FlickerSpeed = 8;

    /// <summary>A shader moves the corners of the fire, and Unity has to know how far. In metres.</summary>
    private const float LargestSize = 130;

    // The rockets at the sides, when they fall off
    private const float SideFireDuration = 3.2f;
    private const float FloodlightsUntil = 70;

    private static readonly int Shape = Shader.PropertyToID("_Shape");
    private static readonly int RocketLight = Shader.PropertyToID("_RocketLight");
    private static readonly int PadLight = Shader.PropertyToID("_PadLight");
    private static readonly int FlamePlace = Shader.PropertyToID("_FlamePlace");
    private static readonly int FireInSky = Shader.PropertyToID("_FireInSky");
    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField]
    private RocketView _rocket;

    [SerializeField]
    private PaintedStopView _stop;

    [SerializeField, Tooltip("Under the engines. Hangs on the rocket")]
    private Renderer _flame;

    [SerializeField, Tooltip("Through the pit. Stays on the ground")]
    private Renderer _river;

    [SerializeField, Tooltip("Up through the hole in the platform. Stays on the ground")]
    private Renderer _licks;

    [SerializeField]
    private Renderer _glow;

    [SerializeField, Tooltip("One for each of the four at its sides")]
    private Renderer[] _sideGlows;

    [SerializeField, Tooltip("Of the fire, on the deck and the robot")]
    private Color _color = new(1, .62f, .30f);

    [SerializeField, Tooltip("In metres: how far the engines are above the slope that they burn on. There the flame ends")]
    private float _slopeBelow = 7;

    private PlayerRig _playerRig;
    private MaterialPropertyBlock _look;
    private Quaternion _moonTurn;
    private Color _moonColor;
    private float _moonLight;
    private float _moon = 1;
    private float _ownLight = 1;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _look = new MaterialPropertyBlock();
        var light = _stop.Light;
        // The player is still in the clouds now, so the light itself is almost off
        (_moonTurn, _moonColor, _moonLight) = (light.transform.localRotation, light.color, _stop.Brightness);
        Prepare(_flame);
        Prepare(_river);
        Prepare(_licks);
        Prepare(_glow);
        foreach (var glow in _sideGlows)
            Prepare(glow);
    }

    private void Prepare(Renderer fire)
    {
        fire.localBounds = new Bounds(Vector3.zero, Vector3.one * LargestSize);
        Show(fire, 0, 0, 0);
    }

    private void OnEnable() => Shine(0, Vector3.zero, 0);

    /// <summary>Other places on this planet have no rocket.</summary>
    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        Shader.SetGlobalVector(FlamePlace, Vector4.zero);
        Shader.SetGlobalVector(FireInSky, Vector4.zero);
    }

    private void LateUpdate()
    {
        var fire = _rocket.FireAt(_rocket.Time);
        if (fire > 0)
            fire *= 1 + Flicker * (2 * Mathf.PerlinNoise(Time.time * FlickerSpeed, 0) - 1);

        var size = _rocket.Rocket.lossyScale.y;
        var height = Mathf.Max(0, _rocket.Rocket.localPosition.y - _rocket.Rest.y);
        var middle = _rocket.Rocket.TransformPoint(Vector3.down * MiddleOfFlame);
        var room = Mathf.Max(ShortestFlame, _slopeBelow + height * 1.1f);
        var length = Mathf.Min(FlameLength * Mathf.Lerp(.45f, 1, fire), room);
        Show(_flame, Mathf.Lerp(.75f, 1, fire) + height / TwiceAsWideAt, length, fire, _rocket.HasSides ? 1 : 0);
        var river = fire * Mathf.SmoothStep(1, 0, height / RiverUntil);
        Show(_river, Mathf.Lerp(.7f, 1.05f, river), RiverLength * Mathf.Lerp(RiverStart, 1, river), river, 1);
        var licks = fire * Mathf.SmoothStep(1, 0, height / LicksUntil);
        Show(_licks, Mathf.Lerp(.6f, 1, licks), LicksLength * Mathf.Lerp(.4f, 1, licks), licks, 1);
        Show(_glow, GlowSize * Mathf.Lerp(.5f, 1, fire), 0, fire);
        ShowSides();
        Shine(fire, middle, height * size);
    }

    /// <summary>On their own they burn out quickly.</summary>
    private void ShowSides()
    {
        if (_rocket.HasSides)
            return;

        var left = Mathf.Clamp01(1 - _rocket.SidesOffFor / SideFireDuration);
        foreach (var glow in _sideGlows)
            Show(glow, SideGlowSize, 0, left * left * .8f);
    }

    /// <param name="sides">From 0 to 1: how strong the fire of the four at the sides is</param>
    private void Show(Renderer fire, float width, float length, float power, float sides = 0)
    {
        _look.SetVector(Shape, new Vector4(width, length, power, sides));
        fire.SetPropertyBlock(_look);
        fire.enabled = power > 0;
    }

    // --- Its light ---

    /// <param name="height">How far the rocket is above its pad, in metres</param>
    private void Shine(float fire, Vector3 middle, float height)
    {
        var toFire = middle - _playerRig.Camera.transform.position;
        var strength = fire > 0 ? fire * Mathf.Pow(LaunchDistance / Mathf.Max(toFire.magnitude, LaunchDistance), FallOff) : 0;
        var back = Mathf.SmoothStep(1, 0, height / AbovePlatformAt);
        Shader.SetGlobalVector(StrikeLight, (Layers(toFire.y) + FromTheClouds * back) * (strength * LandLight));
        Shader.SetGlobalVector(PassingLight, _color * (strength * RobotLight));
        Shader.SetGlobalVector(FlamePlace, new Vector4(middle.x, middle.y, middle.z, fire * SmokeLight));
        Vector4 inSky = _stop.Painting.InverseTransformPoint(middle).normalized;
        inSky.w = strength * SkyLight * Mathf.Lerp(SkyLightOnPad, 1, height / AbovePlatformAt);
        Shader.SetGlobalVector(FireInSky, inSky);

        // On its pad the light comes back from the concrete. In the air it only has its own flame below it
        _ownLight = Mathf.MoveTowards(_ownLight, height > 0 ? OwnLightInTheAir : 1, Time.deltaTime / OwnLightSpeed);
        var floodlights = Mathf.SmoothStep(1, 0, height / FloodlightsUntil);
        Shader.SetGlobalVector(RocketLight, new Vector4(floodlights, fire * _ownLight, 1));
        var pad = Layers(toFire.y);
        Shader.SetGlobalVector(PadLight, new Vector4(1, strength * (pad.x * .5f + pad.y + pad.z * .6f), 1));
        ShineOnDeck(toFire, strength, fire > 0);
    }

    /// <summary>First the moon has to go, because there is only one light with shadows.</summary>
    private void ShineOnDeck(Vector3 toFire, float strength, bool isBurning)
    {
        _moon = Mathf.MoveTowards(_moon, isBurning ? 0 : 1, Time.deltaTime / (isBurning ? MoonGoneAfter : MoonBackAfter));
        var light = _stop.Light;
        if (_moon > 0)
        {
            light.transform.localRotation = _moonTurn;
            light.color = _moonColor;
            _stop.Brightness = _moonLight * _moon;
            return;
        }

        var up = Mathf.Asin(toFire.normalized.y) * Mathf.Rad2Deg;
        light.transform.rotation = Quaternion.LookRotation(-toFire);
        light.color = _color;
        _stop.Brightness = DeckLight * strength * Mathf.SmoothStep(0, 1, up / ShadowsFrom);
    }

    /// <summary>How much of each layer of light there is on the land.</summary>
    /// <param name="height">Of the fire, in metres above the eyes of the player</param>
    private static Vector4 Layers(float height)
    {
        var layers = Vector4.zero;
        for (var i = 0; i < LayerHeights.Length - 1; i++)
        {
            var (low, high) = (LayerHeights[i], LayerHeights[i + 1]);
            if (height > high && i < LayerHeights.Length - 2)
                continue;

            // Higher up the layers are much further apart
            var part = low > 0
                ? Mathf.Log(Mathf.Max(height, low) / low) / Mathf.Log(high / low)
                : Mathf.InverseLerp(low, high, height);
            part = Mathf.SmoothStep(0, 1, part);
            layers[i] = 1 - part;
            layers[i + 1] = part;
            break;
        }

        return layers;
    }
}
