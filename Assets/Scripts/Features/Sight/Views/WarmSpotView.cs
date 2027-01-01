using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// White ice on Iapetus, and the black dust that falls on it. Black gets warm in the Sun, so the ice around it goes away too and the black spot grows. The spot
/// is a small picture that is painted here, and the shader puts it on the ground.
/// </summary>
public class WarmSpotView : MonoBehaviour
{
    private const int Size = 96;
    /// <summary>All of it in this many frames, and then the picture goes to the graphics chip.</summary>
    private const int Parts = 6;

    // Darker than this, from 0 to 1, a place is warm enough for the ice next to it
    private const float Warm = .5f;
    private const float GrowSpeed = 1.05f;
    /// <summary>Some places stay white a bit longer, so the edge is ragged.</summary>
    private const float SlowestPart = .12f;
    private const float Coarse = 9;
    private const float Fine = 31;
    /// <summary>From the middle to the edge of the picture, from 0 to 1. It never gets to the edge itself.</summary>
    private const float GrowsUntil = .84f;
    private const float SlowsDownAt = .45f;

    // Of what falls down, in points of the picture
    private const float SmallestDot = .9f;
    private const float LargestDot = 2.1f;
    private const float DotStrength = .62f;

    // For a player who comes back
    private const int OldDots = 70;
    private const float OldSpread = .30f;
    private const float OldAge = 16;
    private const float OldStep = .25f;

    private static readonly int Spot = Shader.PropertyToID("_Spot");

    [SerializeField, Tooltip("The ground here, seen from the eyes: rows from left to right, from near to far")]
    private MeshFilter _ground;

    [SerializeField, Tooltip("What rises from the edge of the spot, when the ice there gets warm")]
    private ParticleSystem[] _vapour;

    private readonly byte[] _pixels = new byte[Size * Size];
    private readonly float[] _dark = new float[Size * Size];
    private readonly float[] _speed = new float[Size * Size];
    private readonly List<int> _edge = new();
    private Texture2D _picture;
    private Vector3[] _points;
    private int _columns;
    private Bounds _bounds;
    private int _part;
    private float _toCome;

    /// <summary>How much of the ice goes up, in puffs per second.</summary>
    public float Vapour { get; set; }
    /// <summary>The Sun warms it.</summary>
    public bool IsGrowing { get; set; }
    /// <summary>From 0 to 1: how much of the ground here is black.</summary>
    public float Covered { get; private set; }
    public Vector3 Middle => transform.TransformPoint(_bounds.center);

    private void Awake()
    {
        _picture = new Texture2D(Size, Size, TextureFormat.R8, false, true) { wrapMode = TextureWrapMode.Clamp, name = "Spot" };
        _points = _ground.sharedMesh.vertices;
        _bounds = _ground.sharedMesh.bounds;
        _columns = Mathf.RoundToInt(Mathf.Sqrt(_points.Length));
        for (var i = 0; i < _speed.Length; i++)
        {
            var (x, y) = (i % Size / (float)Size, i / Size / (float)Size);
            var away = 2 * Mathf.Max(Mathf.Abs(x - .5f), Mathf.Abs(y - .5f));
            var noise = .65f * Mathf.PerlinNoise(x * Coarse, y * Coarse) + .35f * Mathf.PerlinNoise(x * Fine + 7, y * Fine);
            var fade = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(SlowsDownAt, GrowsUntil, away));
            _speed[i] = Mathf.Max(0, noise - SlowestPart) * fade * 2 * GrowSpeed;
        }

        var look = new MaterialPropertyBlock();
        look.SetTexture(Spot, _picture);
        _ground.GetComponent<Renderer>().SetPropertyBlock(look);
        Upload();
    }

    private void OnDestroy() => Destroy(_picture);

    /// <summary>The player made this spot on an earlier visit.</summary>
    public void Remember()
    {
        var random = new System.Random(5);
        for (var i = 0; i < OldDots; i++)
        {
            var (turn, away) = (random.NextDouble() * Mathf.PI * 2, random.NextDouble() * OldSpread * Size);
            Dot(Size / 2f + (float)(System.Math.Cos(turn) * away), Size / 2f + (float)(System.Math.Sin(turn) * away * .7), LargestDot);
        }

        for (var time = 0f; time < OldAge; time += OldStep)
            Grow(0, Size, OldStep);
        Upload();
    }

    /// <summary>On the ground, right above or under this place.</summary>
    public Vector3 OnGround(Vector3 place)
    {
        var (column, row) = PlaceIn(place, _columns - 1);
        var (x, y) = (Mathf.Clamp(Mathf.RoundToInt(column), 0, _columns - 1), Mathf.Clamp(Mathf.RoundToInt(row), 0, _columns - 1));
        place.y = transform.TransformPoint(_points[y * _columns + x]).y;
        return place;
    }

    /// <summary>A grain of dust lands here.</summary>
    public void Drop(Vector3 place)
    {
        var (x, y) = PlaceIn(place, Size - 1);
        Dot(x, y, Random.Range(SmallestDot, LargestDot));
    }

    /// <summary>In columns and rows.</summary>
    private (float Column, float Row) PlaceIn(Vector3 place, int last)
    {
        var local = transform.InverseTransformPoint(place) - _bounds.min;
        return (local.x / _bounds.size.x * last, local.z / _bounds.size.z * last);
    }

    private void Dot(float x, float y, float radius)
    {
        var reach = Mathf.CeilToInt(radius);
        for (var row = Mathf.Max(0, (int)y - reach); row <= Mathf.Min(Size - 1, (int)y + reach); row++)
        for (var column = Mathf.Max(0, (int)x - reach); column <= Mathf.Min(Size - 1, (int)x + reach); column++)
        {
            var away = new Vector2(column - x, row - y).magnitude / radius;
            if (away < 1)
                _dark[row * Size + column] = Mathf.Min(1, _dark[row * Size + column] + DotStrength * (1 - away * away));
        }
    }

    private void Update()
    {
        var rows = Size / Parts;
        if (IsGrowing)
            Grow(_part * rows, (_part + 1) * rows, Time.deltaTime * Parts);
        _part = (_part + 1) % Parts;
        if (_part == 0)
            Upload();
        for (_toCome += Vapour * Time.deltaTime; _toCome >= 1; _toCome--)
            Rise();
    }

    /// <summary>What lies next to something warm gets warm too.</summary>
    private void Grow(int from, int to, float time)
    {
        for (var row = Mathf.Max(1, from); row < Mathf.Min(Size - 1, to); row++)
        for (var i = row * Size + 1; i < row * Size + Size - 1; i++)
        {
            if (_dark[i] >= 1)
                continue;

            var next = Mathf.Max(Mathf.Max(_dark[i - 1], _dark[i + 1]), Mathf.Max(_dark[i - Size], _dark[i + Size]));
            if (next > Warm)
                _dark[i] = Mathf.Min(1, _dark[i] + _speed[i] * time);
        }
    }

    private void Upload()
    {
        var covered = 0;
        _edge.Clear();
        for (var i = 0; i < _dark.Length; i++)
        {
            _pixels[i] = (byte)(_dark[i] * 255);
            if (_dark[i] > Warm)
                covered++;
            if (_dark[i] > Warm && _dark[i] < .95f)
                _edge.Add(i);
        }

        Covered = covered / (float)_dark.Length;
        _picture.SetPixelData(_pixels, 0);
        _picture.Apply(false);
    }

    /// <summary>From somewhere at the edge, where the ice leaves.</summary>
    private void Rise()
    {
        if (_edge.Count == 0)
            return;

        var i = _edge[Random.Range(0, _edge.Count)];
        var share = new Vector3(i % Size / (Size - 1f), 0, i / Size / (Size - 1f));
        var place = OnGround(transform.TransformPoint(_bounds.min + Vector3.Scale(share, _bounds.size)));
        foreach (var part in _vapour)
            part.Emit(new ParticleSystem.EmitParams { position = part.transform.InverseTransformPoint(place) }, 1);
    }
}
