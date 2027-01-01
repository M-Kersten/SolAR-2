using System.Collections;
using UnityEngine;

/// <summary>
/// Mountains of ice with exactly the skyline that the player drew on the map in front of them. The highest line becomes the edge against the sky, and
/// every other line is a crack in the ice. They are made in small steps, because all of it at once would stop the picture in the headset.
/// </summary>
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class DrawnMountainsView : MonoBehaviour
{
    private const int Columns = 440;
    /// <summary>From the foot up to the ridge.</summary>
    private const int Rows = 46;
    /// <summary>The other side of the ridge, which the player only sees when they walk.</summary>
    private const int RowsBehind = 2;
    private const int AllRows = Rows + RowsBehind;
    private const int ColumnsPerFrame = 28;

    // In degrees, seen from the player
    private const float LeftEnd = -70;
    private const float RightEnd = 106;
    private const float StepAside = (RightEnd - LeftEnd) / (Columns - 1);
    /// <summary>At both ends the land gets as flat as the plain.</summary>
    private const float FlatEnds = 8;
    private const int SoftColumns = 13;

    // In metres
    private const float RidgeDistance = 62;
    private const float NearestFoot = 15;
    private const float FurthestFoot = 34;
    private const float FootBends = 4.5f;
    /// <summary>A mountain that is so high comes as close as it can.</summary>
    private const float HighMountain = 27;
    /// <summary>The edge of the shape is just below the ice of the plain.</summary>
    private const float Buried = .35f;
    private const float BlendHeight = .9f;
    /// <summary>A crack is not on the edge itself, or it would look like a comic book.</summary>
    private const float CrackDepth = 1.3f;

    /// <summary>How many metres the lowest hill goes up in every metre, so that there is always something to see.</summary>
    private const float LowestSlope = .012f;

    // Of the ridges and valleys on a mountain, in parts of its height and in metres
    private const float Rough = .95f;
    private const float RidgeSize = 17;
    private const float HighestPart = .97f;
    private const float LowestPart = .80f;

    // Of the table with the ground
    private const float GroundLeft = -80;
    private const float GroundStepAside = 2;
    private const float GroundNearest = 12;
    private const float GroundStepAway = 2;
    private const int GroundColumns = 100;
    private const int GroundRows = 28;

    private static readonly int Drawing = Shader.PropertyToID("_Drawing");

    [SerializeField, Tooltip("How high the ice is here, in metres from the eyes: 28 distances, for 100 directions")]
    private float[] _ground;

    [SerializeField, Tooltip("To the Sun")]
    private Vector3 _sun = Vector3.up;

    private readonly Vector3[] _ways = new Vector3[Columns];
    private readonly float[] _slopes = new float[Columns];
    private readonly float[] _softSlopes = new float[Columns];
    private readonly float[] _feet = new float[Columns];
    /// <summary>Where each column comes to the map: how far to the right, and how far away.</summary>
    private readonly Vector2[] _onMap = new Vector2[Columns];
    private readonly Vector3[] _places = new Vector3[Columns * AllRows];
    private readonly Vector3[] _normals = new Vector3[Columns * AllRows];
    private readonly float[] _rises = new float[Columns * AllRows];
    private readonly Vector2[] _drawn = new Vector2[Columns * AllRows];
    private readonly Color32[] _light = new Color32[Columns * AllRows];
    private Renderer _renderer;
    private Material _skin;
    private Mesh _mesh;
    private Vector3 _eyes;

    /// <summary>They stand there.</summary>
    public bool IsMade => _renderer.enabled;

    private void Awake()
    {
        _renderer = GetComponent<Renderer>();
        _renderer.enabled = false;
        _skin = _renderer.material;
        _mesh = new Mesh { name = "Drawn mountains" };
        _mesh.MarkDynamic();
        GetComponent<MeshFilter>().sharedMesh = _mesh;
    }

    private void OnDestroy()
    {
        Destroy(_mesh);
        Destroy(_skin);
    }

    public void Clear() => _renderer.enabled = false;

    /// <summary>Makes them from the drawing. Everything is ready when this is done, some 40 frames later.</summary>
    /// <param name="eyes">Of the player. Seen from there the ridge is where the line was</param>
    public IEnumerator Make(StandingMapView map, Vector3 eyes)
    {
        _eyes = transform.InverseTransformPoint(eyes);
        _skin.SetTexture(Drawing, map.Picture);
        MeasureSkyline(map);
        for (var column = 0; column < Columns; column++)
        {
            Raise(column, map);
            if (column % ColumnsPerFrame == ColumnsPerFrame - 1)
                yield return null;
        }

        for (var column = 0; column < Columns; column++)
        {
            for (var row = 0; row < AllRows; row++)
                _normals[At(column, row)] = NormalAt(column, row);
            if (column % (ColumnsPerFrame * 3) == 0)
                yield return null;
        }

        for (var column = 0; column < Columns; column++)
        {
            for (var row = 0; row < AllRows; row++)
                _light[At(column, row)] = LightAt(column, row);
            if (column % ColumnsPerFrame == ColumnsPerFrame - 1)
                yield return null;
        }

        Print();
        _renderer.enabled = true;
    }

    private static int At(int column, int row) => row * Columns + column;

    private void MeasureSkyline(StandingMapView map)
    {
        for (var column = 0; column < Columns; column++)
        {
            var yaw = (LeftEnd + StepAside * column) * Mathf.Deg2Rad;
            _ways[column] = new Vector3(Mathf.Sin(yaw), 0, Mathf.Cos(yaw));
            var slope = map.SlopeAt(_eyes, _ways[column], out var x, out var distance);
            _onMap[column] = new Vector2(x, distance);
            var isInside = Mathf.Clamp01(Mathf.Min(column, Columns - 1 - column) * StepAside / FlatEnds);
            _slopes[column] = Mathf.Lerp(LowestSlope, Mathf.Max(LowestSlope, slope), Mathf.SmoothStep(0, 1, isInside));
        }

        for (var column = 0; column < Columns; column++)
        {
            var (sum, weight) = (0f, 0f);
            for (var aside = -SoftColumns; aside <= SoftColumns; aside++)
            {
                var part = 1 + Mathf.Cos(Mathf.PI * aside / (SoftColumns + 1));
                sum += _slopes[Mathf.Clamp(column + aside, 0, Columns - 1)] * part;
                weight += part;
            }

            _softSlopes[column] = sum / weight;
            var high = Mathf.Clamp01(_softSlopes[column] * RidgeDistance / HighMountain);
            var bend = Mathf.PerlinNoise(column * .031f, 3.3f) * 2 - 1;
            _feet[column] = Mathf.Lerp(FurthestFoot, NearestFoot + FootBends / 2, high) + bend * FootBends;
        }
    }

    /// <summary>One line from the plain up to the ridge, away from the player.</summary>
    private void Raise(int column, StandingMapView map)
    {
        var way = _ways[column];
        var slope = _slopes[column];
        for (var row = 0; row < AllRows; row++)
        {
            var passed = Mathf.Min(1, row / (Rows - 1f));
            var behind = Mathf.Max(0, row - Rows + 1);
            var distance = Mathf.Lerp(_feet[column], RidgeDistance, Mathf.Pow(passed, .9f)) + behind * 2.5f;
            var place = new Vector3(_eyes.x + way.x * distance, 0, _eyes.z + way.z * distance);
            var ground = GroundAt(place);

            // What the player drew precisely is only close to the ridge. Below that the mountain is as wide as real ones
            var sharp = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.5f, 1, passed));
            var top = _eyes.y + Mathf.Lerp(_softSlopes[column], slope, sharp) * RidgeDistance;
            var whole = Mathf.Max(0, top - ground);
            var steep = passed * passed;
            var rise = whole * (.24f * passed + .76f * steep * Mathf.Sqrt(passed));
            var middle = Mathf.Pow(4 * passed * (1 - passed), .75f);
            rise += (Edges(place.x / RidgeSize, place.z / RidgeSize) - .40f) * middle * whole * Rough;
            rise -= Buried * (1 - passed) * (1 - passed) * (1 - passed);

            // Nothing sticks out above the line of the player, seen from their eyes
            var seen = (ground + rise - _eyes.y) / distance;
            seen = row >= Rows - 1 ? slope : Below(slope * Mathf.Lerp(LowestPart, HighestPart, passed), seen);
            place.y = _eyes.y + seen * distance - behind * behind * 1.5f;
            var at = At(column, row);
            _places[at] = place;
            _rises[at] = place.y - ground;
            var (x, away) = (_onMap[column].x, _onMap[column].y);
            _drawn[at] = new Vector2(x, map.PlaceOfHeight(_eyes.y + (place.y - _eyes.y) / distance * away));
        }
    }

    /// <summary>The same, or a bit less than the most that it can be.</summary>
    private static float Below(float most, float value)
    {
        var room = most * .22f + .002f;
        var knee = most - room;
        return value < knee ? value : knee + room * (1 - Mathf.Exp((knee - value) / room));
    }

    /// <summary>Sharp ridges with smooth valleys between them, from 0 to 1.</summary>
    private static float Edges(float x, float z)
    {
        // They bend, or they would all lie the same way
        var bend = Mathf.PerlinNoise(x * .7f + 40.3f, z * .7f + 11.9f) - .5f;
        x += bend * 1.1f + 20;
        z += bend * .8f + 20;
        var (sum, size, weight) = (0f, .52f, 1f);
        for (var i = 0; i < 4; i++)
        {
            var edge = 1 - Mathf.Abs(Mathf.PerlinNoise(x, z) * 2 - 1) * 1.25f;
            edge = Mathf.Max(0, edge);
            edge *= edge * weight;
            sum += edge * size;
            weight = Mathf.Clamp01(edge * 1.8f);
            size *= .52f;
            (x, z) = (x * .83f * 2.05f - z * .56f * 2.05f + 71, x * .56f * 2.05f + z * .83f * 2.05f + 33);
        }

        return sum;
    }

    /// <summary>In metres from the eyes of the painter.</summary>
    private float GroundAt(Vector3 place)
    {
        var column = (Mathf.Atan2(place.x, place.z) * Mathf.Rad2Deg - GroundLeft) / GroundStepAside;
        var row = (Mathf.Sqrt(place.x * place.x + place.z * place.z) - GroundNearest) / GroundStepAway;
        column = Mathf.Clamp(column, 0, GroundColumns - 1.001f);
        row = Mathf.Clamp(row, 0, GroundRows - 1.001f);
        var (left, close) = ((int)column, (int)row);
        var at = close * GroundColumns + left;
        return Mathf.Lerp(
            Mathf.Lerp(_ground[at], _ground[at + 1], column - left),
            Mathf.Lerp(_ground[at + GroundColumns], _ground[at + GroundColumns + 1], column - left),
            row - close);
    }

    private Vector3 NormalAt(int column, int row)
    {
        var (left, right) = (Mathf.Max(0, column - 1), Mathf.Min(Columns - 1, column + 1));
        var (below, above) = (Mathf.Max(0, row - 1), Mathf.Min(AllRows - 1, row + 1));
        var across = _places[At(right, row)] - _places[At(left, row)];
        var up = _places[At(column, above)] - _places[At(column, below)];
        return Vector3.Cross(up, across).normalized;
    }

    /// <summary>Red: how much of the Sun. Green: how much of the sky. Blue: above the plain. Alpha: below the ridge.</summary>
    private Color32 LightAt(int column, int row)
    {
        var at = At(column, row);
        // What is lower than the ice around it gets less light
        const int aside = 5, along = 3;
        var around = _rises[At(Mathf.Max(0, column - aside), row)] + _rises[At(Mathf.Min(Columns - 1, column + aside), row)]
            + _rises[At(column, Mathf.Max(0, row - along))] + _rises[At(column, Mathf.Min(Rows - 1, row + along))];
        var sky = Mathf.Clamp(1 - .30f * (around / 4 - _rises[at]), .25f, 1);
        var below = (_slopes[column] * RidgeDistance - (_places[at].y - _eyes.y) * RidgeDistance / Away(_places[at])) / CrackDepth;
        return new Color(SunAt(at), sky, _rises[at] / BlendHeight, below);
    }

    /// <summary>Whether another ridge is in front of the Sun.</summary>
    private float SunAt(int at)
    {
        var lit = 1f;
        var step = 1.1f;
        for (var i = 0; i < 9 && lit > 0; i++, step *= 1.45f)
        {
            var place = _places[at] + _normals[at] * .35f + _sun * step;
            lit = Mathf.Min(lit, .5f + (place.y - HeightAt(place)) / (.06f * step + .3f));
        }

        return Mathf.SmoothStep(0, 1, Mathf.Clamp01(lit));
    }

    private float Away(Vector3 place)
    {
        var (x, z) = (place.x - _eyes.x, place.z - _eyes.z);
        return Mathf.Sqrt(x * x + z * z);
    }

    /// <summary>Of the mountains, and far below them where there are none.</summary>
    private float HeightAt(Vector3 place)
    {
        const float none = -100;
        var yaw = Mathf.Atan2(place.x - _eyes.x, place.z - _eyes.z) * Mathf.Rad2Deg;
        var column = Mathf.RoundToInt((yaw - LeftEnd) / StepAside);
        if (column is < 0 or >= Columns)
            return none;

        var passed = (Away(place) - _feet[column]) / (RidgeDistance - _feet[column]);
        if (passed is < 0 or >= 1)
            return none;

        var row = Mathf.Pow(passed, 1 / .9f) * (Rows - 1);
        var close = Mathf.Min((int)row, Rows - 2);
        return Mathf.Lerp(_places[At(column, close)].y, _places[At(column, close + 1)].y, row - close);
    }

    private void Print()
    {
        var isNew = _mesh.vertexCount == 0;
        _mesh.SetVertices(_places);
        _mesh.SetNormals(_normals);
        _mesh.SetUVs(0, _drawn);
        _mesh.SetColors(_light);
        if (isNew)
            _mesh.SetTriangles(Faces(), 0);
        _mesh.RecalculateBounds();
    }

    private static int[] Faces()
    {
        var faces = new int[(Columns - 1) * (AllRows - 1) * 6];
        var i = 0;
        for (var row = 0; row + 1 < AllRows; row++)
        {
            for (var column = 0; column + 1 < Columns; column++)
            {
                var (left, right) = (At(column, row), At(column + 1, row));
                (faces[i], faces[i + 1], faces[i + 2]) = (left, left + Columns, right + Columns);
                (faces[i + 3], faces[i + 4], faces[i + 5]) = (left, right + Columns, right);
                i += 6;
            }
        }

        return faces;
    }
}
