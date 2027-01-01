using System;
using UnityEngine;

/// <summary>
/// The sky and the clouds at the pole of Uranus, on any day of its long year. The clouds are painted with light from five sides, and
/// LongDay.hlsl mixes those for where the Sun is. Everything on the deck gets the light of that moment too.
/// </summary>
[RequireComponent(typeof(PaintedStopView))]
public class LongDayView : MonoBehaviour
{
    /// <summary>What the sums in LongDay.hlsl give for one place of the Sun. Measured with ready_long_day.py.</summary>
    [Serializable]
    private struct Moment
    {
        public PlaceLight Around;
        public Color LightClouds;
        public Color DarkClouds;
    }

    // In degrees. The pole points nearly at the Sun in the middle of the summer
    private const float SunComesUpAt = 10;
    private const float FromZenith = 7.8f;
    /// <summary>How far the Sun had gone round in each of the paintings.</summary>
    private static readonly float[] Painted = { 4, 42, 86, 138, 176 };

    /// <summary>In degrees above the clouds. From here on only the stars give light, and that comes from above.</summary>
    private const float NoSunBelow = -2.2f;
    private const float HighestPainted = 86;
    private static readonly Vector3 StarLight = new(.007f, .017f, .027f);

    /// <summary>In degrees above the clouds: the lanterns are lit when the Sun is lower.</summary>
    private const float LanternsBelow = 1.5f;
    /// <summary>The Sun below the clouds gives no light. Everybody still has to know that there is one, so a bit is left, from above.</summary>
    private const float LeastSunlight = .03f;
    private const float LowestLight = 3;
    /// <summary>Of the light from below. The floor of the deck keeps most of it away.</summary>
    private const float FromBelowOnDeck = .2f;

    private static readonly int SunPlace = Shader.PropertyToID("_LongDaySun");
    private static readonly int SunColor = Shader.PropertyToID("_LongDaySunColor");
    private static readonly int Ambient = Shader.PropertyToID("_LongDayAmbient");
    private static readonly int Zenith = Shader.PropertyToID("_LongDayZenith");
    private static readonly int Horizon = Shader.PropertyToID("_LongDayHorizon");
    private static readonly int Glow = Shader.PropertyToID("_LongDayGlow");
    private static readonly int Ahead = Shader.PropertyToID("_LongDayAhead");
    private static readonly int Behind = Shader.PropertyToID("_LongDayBehind");
    private static readonly int Visitor = Shader.PropertyToID("_LongDayVisitor");
    private static readonly int PlanetShine = Shader.PropertyToID("_PlanetShine");

    [SerializeField, Tooltip("From half a turn before sunrise to half a turn after it, all as far apart")]
    private Moment[] _moments;

    [SerializeField, Tooltip("Of the Sun, high in the sky")]
    private float _sunlight = 1.35f;

    [SerializeField, Tooltip("Of the lanterns, on the deck and on the signs")]
    private Color _lanternsAbove = new(.27f, .225f, .18f);

    [SerializeField]
    private Color _lanternsBelow = new(.16f, .135f, .115f);

    [SerializeField]
    private Vector3 _lanternShine = new(.06f, .044f, .028f);

    private PaintedStopView _stop;
    private SailingDeckView _deck;
    private float _year = float.NaN;

    /// <summary>In degrees above the clouds.</summary>
    public float SunHeight { get; private set; }

    /// <summary>The date, with the part of the year behind it.</summary>
    public float Year
    {
        get => _year;
        set
        {
            if (_year == value)
                return;

            _year = value;
            Show(UranusYear.TurnOn(value));
        }
    }

    private void Awake()
    {
        _stop = GetComponent<PaintedStopView>();
        Year = UranusYear.Today;
        // Not earlier: it is still at the place before this one, and it looks at the light here when it comes
        _deck = GetComponentInParent<SailingDeckView>();
    }

    private void OnDestroy() => ShowVisitor(Vector3.up, 0);

    /// <summary>A light that goes through the night.</summary>
    /// <param name="direction">Seen from the deck, as in the painting</param>
    /// <param name="brightness">From 0 to 1</param>
    public void ShowVisitor(Vector3 direction, float brightness)
    {
        direction = direction.normalized;
        Shader.SetGlobalVector(Visitor, new Vector4(direction.x, direction.y, direction.z, brightness));
    }

    /// <param name="turn">How far the Sun has gone round since it came up, in degrees</param>
    private void Show(float turn)
    {
        var sun = DirectionAt(turn);
        SunHeight = Mathf.Asin(sun.y) * Mathf.Rad2Deg;
        var day = Smooth(-7, 16, SunHeight);
        var high = Smooth(2, 34, SunHeight);
        var dusk = Smooth(-13, 2, SunHeight);
        var noon = high * day;

        // The air takes the red out of a low Sun, so here it goes down in blue and turquoise
        var color = Mix(new Vector3(.20f, .74f, 1), new Vector3(.80f, .80f, .75f), high) * (Smooth(-2.2f, 5, SunHeight) * Mathf.Lerp(.5f, 1, high));
        var starlight = StarLight * (1 - Smooth(-12, NoSunBelow, SunHeight));
        var zenith = Mix(Mix(new Vector3(.0004f, .0010f, .0022f), new Vector3(.0035f, .022f, .060f), dusk), new Vector3(.020f, .115f, .165f), noon);
        var horizon = Mix(Mix(new Vector3(.0010f, .0034f, .0058f), new Vector3(.030f, .150f, .235f), dusk), new Vector3(.27f, .56f, .60f), noon);
        var ambient = Mix(Mix(new Vector3(.0016f, .0040f, .0068f), new Vector3(.014f, .066f, .105f), dusk), new Vector3(.050f, .165f, .190f), noon);
        var glow = new Vector3(.10f, .62f, .86f) * (Smooth(-12, 1, SunHeight) * (1 - high) * .85f) + new Vector3(.42f, .60f, .62f) * (high * .2f);
        var stars = (1 - Smooth(-9, 3, SunHeight)) * 1.25f;

        Shader.SetGlobalVector(SunPlace, new Vector4(sun.x, sun.y, sun.z, Smooth(-1.6f, .8f, SunHeight)));
        Shader.SetGlobalVector(SunColor, Vector3.Scale(color, new Vector3(.93f, 1, .985f)) + starlight);
        Shader.SetGlobalVector(Ambient, ambient);
        Shader.SetGlobalVector(Zenith, zenith);
        Shader.SetGlobalVector(Horizon, new Vector4(horizon.x, horizon.y, horizon.z, stars));
        Shader.SetGlobalVector(Glow, glow);
        ShowShares(SunHeight < NoSunBelow ? HighestPainted : Mathf.Clamp(Mathf.Repeat(turn, 360), Painted[0], Painted[^1]));
        ShowOnDeck(turn, sun, color);
    }

    /// <summary>From the player, as in the painting: up ahead, nearly over their head, and down behind them.</summary>
    private static Vector3 DirectionAt(float turn)
    {
        var way = Quaternion.Euler(0, SunComesUpAt, 0);
        var highest = Quaternion.AngleAxis(-FromZenith, Vector3.forward) * Vector3.up;
        return way * (Vector3.forward * Mathf.Cos(turn * Mathf.Deg2Rad) + highest * Mathf.Sin(turn * Mathf.Deg2Rad));
    }

    /// <summary>The two paintings with the Sun closest to where it is now. Together they give as much light as one.</summary>
    private static void ShowShares(float turn)
    {
        Span<float> share = stackalloc float[Painted.Length];
        var next = 1;
        while (next < Painted.Length - 1 && turn > Painted[next])
            next++;
        var passed = Mathf.InverseLerp(Painted[next - 1], Painted[next], turn);
        var last = Mathf.Cos(passed * Mathf.PI / 2);
        share[next - 1] = last * last;
        share[next] = 1 - last * last;
        Shader.SetGlobalVector(Ahead, new Vector3(share[0], share[1], share[2]));
        Shader.SetGlobalVector(Behind, new Vector2(share[3], share[4]));
    }

    private void ShowOnDeck(float turn, Vector3 sun, Vector3 color)
    {
        var place = Mathf.Repeat(turn + 180, 360) / 360 * (_moments.Length - 1);
        var from = _moments[(int)place];
        var to = _moments[Mathf.Min((int)place + 1, _moments.Length - 1)];
        var passed = place - (int)place;
        var around = PlaceLight.Lerp(from.Around, to.Around, passed);
        var dark = 1 - Smooth(-1, 4, SunHeight);

        _stop.LightClouds = Color.Lerp(from.LightClouds, to.LightClouds, passed);
        _stop.DarkClouds = Color.Lerp(from.DarkClouds, to.DarkClouds, passed);
        _stop.IsDark = SunHeight < LanternsBelow;
        _stop.FromAbove = Brightest(FromSide(around, Vector3.up, 1), _lanternsAbove * dark);
        _stop.FromBelow = Brightest(FromSide(around, Vector3.down, FromBelowOnDeck), _lanternsBelow * dark);
        var lowest = Vector3.ProjectOnPlane(sun, Vector3.up).normalized + Vector3.up * Mathf.Tan(LowestLight * Mathf.Deg2Rad);
        _stop.Light.transform.localRotation = Quaternion.LookRotation(-(SunHeight > LowestLight ? sun : lowest));
        var brightest = Mathf.Max(color.x, color.y, color.z, .001f);
        _stop.Light.color = new Color(color.x / brightest, color.y / brightest, color.z / brightest).gamma;
        _stop.Brightness = Mathf.Max(LeastSunlight, _sunlight * brightest / .8f);

        // Their light comes from below, and it is not in the painting
        var lanterns = _lanternShine * (dark * .5f);
        around.Average += lanterns;
        around.Red += Vector3.down * lanterns.x;
        around.Green += Vector3.down * lanterns.y;
        around.Blue += Vector3.down * lanterns.z;
        _stop.LightAround = around;
        Shader.SetGlobalVector(PlanetShine, _lanternShine * dark);
        // In the clouds the deck does this itself
        if (_deck != null && _stop.Clouds <= 0)
            _deck.ShowLight();
    }

    private static Color FromSide(in PlaceLight light, Vector3 side, float part)
    {
        var average = light.Average;
        var red = average.x + Vector3.Dot(light.Red, side);
        var green = average.y + Vector3.Dot(light.Green, side);
        var blue = average.z + Vector3.Dot(light.Blue, side);
        var color = new Color(red, green, blue) * part;
        color.a = 1;
        return color.gamma;
    }

    private static Color Brightest(Color one, Color other) => new(Mathf.Max(one.r, other.r), Mathf.Max(one.g, other.g), Mathf.Max(one.b, other.b));

    private static Vector3 Mix(Vector3 from, Vector3 to, float passed) => Vector3.Lerp(from, to, passed);

    private static float Smooth(float from, float to, float value) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, value));
}
