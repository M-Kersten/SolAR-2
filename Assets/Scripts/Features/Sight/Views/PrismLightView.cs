using UnityEngine;

/// <summary>
/// The light of a lantern that falls through a diamond, and leaves it as small streaks of all colors. It follows real rays through the real shape,
/// so the streaks move the way they should when the player turns the diamond. They fall on the sea, the icebergs, the deck and the robot.
/// </summary>
public class PrismLightView : MonoBehaviour
{
    /// <summary>The same as in PrismLight.shader.</summary>
    private const int MostSpots = 128;
    /// <summary>For every lantern.</summary>
    private const int Rays = 24;
    private const int MostBounces = 5;
    private const float Weakest = .025f;
    /// <summary>Real diamonds spread the colors less. This is far easier to see.</summary>
    private const float Spread = .17f;
    /// <summary>In radii of the diamond.</summary>
    private const float Beam = .95f;
    /// <summary>In radians: every next ray turns this far, and then they are spread evenly.</summary>
    private const float GoldenAngle = 2.39996f;

    // In metres
    private const float DeckRadius = 1.42f;
    private const float AboveDeck = .006f;
    private const float RobotRadius = .17f;
    private const float RobotBelowHead = .16f;
    private const float FurthestAway = 60;
    /// <summary>Something that shines on a thing has to be in front of it.</summary>
    private const float InFront = .94f;

    /// <summary>In metres, for every metre away.</summary>
    private const float Width = .021f;
    private const float WidthOnDeck = .03f;
    private const float Brightness = 1.9f;
    /// <summary>Below 1 the weak ones are easier to see.</summary>
    private const float Evenness = .55f;

    // The size of the table with distances
    private const int Columns = 96;
    private const int Rows = 48;

    private static readonly int Starts = Shader.PropertyToID("_Starts");
    private static readonly int Ends = Shader.PropertyToID("_Ends");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField, Tooltip("A mesh with a square for every streak")]
    private Renderer _spots;

    [SerializeField, Tooltip("The flames of the lanterns on the deck")]
    private Transform[] _lanterns;

    [SerializeField, Tooltip("How far away everything is, for every direction. Written by the painter")]
    private TextAsset _distances;

    private readonly Vector4[] _starts = new Vector4[MostSpots];
    private readonly Vector4[] _ends = new Vector4[MostSpots];
    private BotModel _botModel;
    private MaterialPropertyBlock _look;
    private byte[] _away;
    private int _count;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _look = new MaterialPropertyBlock();
        _away = _distances.bytes;
        _spots.enabled = false;
    }

    /// <param name="strength">From 0 to 1</param>
    public void Shine(Transform diamond, float strength)
    {
        _spots.enabled = strength > .01f;
        if (!_spots.enabled)
            return;

        _count = 0;
        foreach (var lantern in _lanterns)
            ShineFrom(lantern.position, diamond);

        for (var i = _count; i < MostSpots; i++)
            _starts[i] = _ends[i] = Vector4.zero;
        _look.SetVectorArray(Starts, _starts);
        _look.SetVectorArray(Ends, _ends);
        _look.SetFloat(Strength, strength * Brightness);
        _spots.SetPropertyBlock(_look);
    }

    private void ShineFrom(Vector3 lantern, Transform diamond)
    {
        var lamp = diamond.InverseTransformPoint(lantern);
        var toLamp = lamp.normalized;
        var right = Vector3.Cross(toLamp, Mathf.Abs(toLamp.y) < .9f ? Vector3.up : Vector3.right).normalized;
        var up = Vector3.Cross(right, toLamp);
        for (var i = 0; i < Rays; i++)
        {
            var (around, beside) = (i * GoldenAngle, Beam * Mathf.Sqrt((i + .5f) / Rays));
            var goal = (right * Mathf.Cos(around) + up * Mathf.Sin(around)) * beside;
            Follow(diamond, lamp, (goal - lamp).normalized);
        }
    }

    /// <summary>At every side a part of the light gets out, and the rest bounces on.</summary>
    private void Follow(Transform diamond, Vector3 from, Vector3 way)
    {
        if (!DiamondShape.Enter(from, way, out var place, out var side))
            return;

        var left = 1 - DiamondShape.Mirror(-Vector3.Dot(way, side));
        DiamondShape.Bend(way, side, DiamondShape.Index, out way);
        for (var bounce = 0; bounce <= MostBounces && left > Weakest && _count < MostSpots; bounce++)
        {
            side = DiamondShape.Next(ref place, way);
            if (DiamondShape.Bend(way, -side, 1 / DiamondShape.Index, out var middle))
            {
                var mirrored = DiamondShape.Mirror(Vector3.Dot(middle, side));
                DiamondShape.Bend(way, -side, 1 / (DiamondShape.Index - Spread), out var red);
                if (!DiamondShape.Bend(way, -side, 1 / (DiamondShape.Index + Spread), out var violet))
                    violet = 2 * middle - red;
                if (left * (1 - mirrored) > Weakest)
                    Throw(diamond.TransformPoint(place), diamond.TransformDirection(red), diamond.TransformDirection(violet), left * (1 - mirrored));
                left *= mirrored;
            }

            way = Vector3.Reflect(way, side);
        }
    }

    private void Throw(Vector3 from, Vector3 red, Vector3 violet, float brightness)
    {
        var deck = transform;
        var height = Vector3.Dot(from - deck.position, deck.up);
        // On the deck itself
        if (red.y < -.05f && violet.y < -.05f)
        {
            var (start, end) = (from - red * ((height - AboveDeck) / red.y), from - violet * ((height - AboveDeck) / violet.y));
            if ((start - deck.position).magnitude < DeckRadius && (end - deck.position).magnitude < DeckRadius)
            {
                Add(start, end, brightness, -WidthOnDeck);
                return;
            }
        }

        var far = AwayAt(deck.InverseTransformDirection(red)) * InFront;
        if (_botModel.HeadTop != null)
        {
            var toRobot = _botModel.HeadTop.position + Vector3.down * RobotBelowHead - from;
            var along = Vector3.Dot(toRobot, red);
            if (along > 0 && (toRobot - red * along).magnitude < RobotRadius)
                far = Mathf.Max(.1f, along - RobotRadius);
        }

        Add(from + red * far, from + violet * far, brightness, far * Width);
    }

    private void Add(Vector3 start, Vector3 end, float brightness, float width)
    {
        _starts[_count] = new Vector4(start.x, start.y, start.z, Mathf.Pow(brightness, Evenness));
        _ends[_count] = new Vector4(end.x, end.y, end.z, width);
        _count++;
    }

    /// <summary>In metres. From the eyes of the player, but everything is so far away that a hand sees the same.</summary>
    private float AwayAt(Vector3 way)
    {
        var column = (int)((Mathf.Atan2(way.x, way.z) / (2 * Mathf.PI) + .5f) * Columns);
        var row = (int)((.5f - Mathf.Asin(Mathf.Clamp(way.y, -1, 1)) / Mathf.PI) * Rows);
        var part = _away[Mathf.Clamp(row, 0, Rows - 1) * Columns + Mathf.Clamp(column, 0, Columns - 1)] / 255f;
        return part * part * FurthestAway;
    }
}
