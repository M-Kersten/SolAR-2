using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

/// <summary>
/// Draws in the air: thin lines that have a place in the room, and soft shapes that hide what is behind them. What it draws belongs
/// to a step, and in every step it goes from one line to the next, like a hand that draws while somebody talks. Everything is
/// in metres, seen from the player: X to the right, Y up, and Z away from them.
/// </summary>
public class SketchPen
{
    public static readonly Color Cream = new(.965f, .867f, .69f);
    public static readonly Color Coral = new(.941f, .541f, .365f);
    public static readonly Color Ice = new(.60f, .83f, .93f);
    public static readonly Color Red = new(.93f, .38f, .32f);
    public static readonly Color Green = new(.52f, .84f, .55f);
    public static readonly Color Blue = new(.42f, .62f, .96f);
    /// <summary>For a soft shape: it only hides what is behind it.</summary>
    public static readonly Color Shade = new(.10f, .20f, .21f, .62f);

    public const float Thick = .0085f;
    public const float Normal = .006f;
    public const float Thin = .004f;

    /// <summary>In seconds, for a line of a metre. A short line takes longer than its part of that.</summary>
    private const float Slowness = .42f;
    /// <summary>A quick hand is already on its way to the next line. This part of a line first has to be there.</summary>
    private const float Overlap = .5f;
    /// <summary>In metres, between two corners of a line.</summary>
    private const float Piece = .022f;
    /// <summary>A hand is never quite still. In metres, and per metre.</summary>
    private const float Trembling = .0016f;
    private const float TremblingSpeed = 17;
    /// <summary>For round ends and the edge of ink, in metres.</summary>
    private const float EndRoom = .012f;
    private const int Forever = 50;
    /// <summary>A drawing with many lines goes faster, or the next sentence is there before it is done. In seconds.</summary>
    private const float LongestStep = 2.4f;

    private readonly Material _lineMaterial;
    private readonly Material _washMaterial;
    private readonly List<Part> _parts = new();
    /// <summary>When the pen can start with the next line of every step, in seconds after that began.</summary>
    private readonly List<float> _next = new();
    /// <summary>When the last line of every step is there.</summary>
    private readonly List<float> _ends = new();
    /// <summary>The steps in which something has to come at the right moment.</summary>
    private readonly HashSet<int> _timed = new();
    private Part _part;
    private int _step;
    private float _until;

    public Color Ink { get; set; } = Cream;
    public float Width { get; set; } = Normal;
    /// <summary>In metres, and metres per second. Negative for dots, and 0 for a line without gaps.</summary>
    private (float Length, float Speed) _gaps;
    private int _strokes;

    public SketchPen(Transform sketch, Material lineMaterial, Material washMaterial)
    {
        _lineMaterial = lineMaterial;
        _washMaterial = washMaterial;
        _part = new Part(sketch);
        _parts.Add(_part);
    }

    /// <summary>When everything of that step is there, in seconds.</summary>
    public float EndOf(int step) => step < _ends.Count ? _ends[step] : 0;

    // --- What comes next ---

    /// <summary>Everything from now on appears in this step, and is gone after the last one.</summary>
    /// <param name="last">Negative when it stays until the end</param>
    /// <param name="leavesAt">So many seconds after the last one began, it is gone already. 0 for after that</param>
    public void On(int step, int last = -1, float leavesAt = 0)
    {
        _step = step;
        _until = (last < 0 ? Forever : last) + leavesAt / 100;
        while (_ends.Count <= step)
        {
            _next.Add(0);
            _ends.Add(0);
        }

        (Ink, Width) = (Cream, Normal);
        Solid();
    }

    /// <summary>Lines without gaps.</summary>
    public void Solid() => _gaps = default;

    /// <summary>Lines with gaps, and the dashes go along them.</summary>
    /// <param name="length">Of a dash with its gap, in metres</param>
    /// <param name="speed">In metres per second. Negative for back to the start of the line</param>
    public void Dashes(float length, float speed = 0) => _gaps = (length, speed);

    /// <summary>Only dots, as large as the line is wide.</summary>
    public void Dots(float gap, float speed = 0) => _gaps = (-gap, speed);

    /// <summary>The next line comes this much later, when somebody says what it is about.</summary>
    /// <param name="time">In seconds after the step began</param>
    public void At(float time)
    {
        _next[_step] = time;
        _timed.Add(_step);
    }

    /// <summary>Something that moves. What the pen draws from now on is in there, until it draws in something else.</summary>
    public Transform In(string name, Vector3 place = default, Transform parent = null)
    {
        var thing = new GameObject(name).transform;
        thing.SetParent(parent != null ? parent : _parts[0].Transform, false);
        thing.localPosition = place;
        _part = new Part(thing);
        _parts.Add(_part);
        return thing;
    }

    /// <summary>The pen draws in the sketch itself again.</summary>
    public void Back() => _part = _parts[0];

    /// <summary>Everything is drawn, so it can be shown. In every frame, one thing that moves on its own.</summary>
    public IEnumerator Finish()
    {
        var haste = _ends.Select((end, step) => _timed.Contains(step) ? 1 : Mathf.Min(1, LongestStep / Mathf.Max(end, .01f))).ToArray();
        for (var step = 0; step < _ends.Count; step++)
            _ends[step] *= haste[step];
        foreach (var part in _parts)
        {
            part.Finish(_lineMaterial, _washMaterial, haste);
            yield return null;
        }
    }

    public void Destroy()
    {
        foreach (var part in _parts)
            part.Destroy();
    }

    // --- Lines ---

    /// <summary>Straight from point to point, with sharp corners.</summary>
    public void Line(params Vector3[] points)
    {
        for (var i = 1; i < points.Length; i++)
        {
            var steps = Mathf.Max(1, Mathf.RoundToInt(Vector3.Distance(points[i - 1], points[i]) / Piece));
            var (from, to) = (points[i - 1], points[i]);
            // In a corner the pen goes straight on
            Stroke(Enumerable.Range(0, steps + 1).Select(step => Vector3.Lerp(from, to, (float)step / steps)).ToArray(), i < points.Length - 1);
        }
    }

    /// <summary>Smoothly through all points.</summary>
    public void Curve(params Vector3[] points) => Stroke(Smooth(points, false));

    /// <summary>The same, and back to the first one.</summary>
    public void Loop(params Vector3[] points) => Stroke(Smooth(points, true));

    /// <summary>Wherever this goes while the number goes from 0 to 1.</summary>
    public void Path(Func<float, Vector3> place, int pieces = 48)
    {
        Stroke(Enumerable.Range(0, pieces + 1).Select(piece => place((float)piece / pieces)).ToArray());
    }

    /// <param name="turn">Without it, the circle faces the player</param>
    /// <param name="from">In degrees with the clock, and 0 is at the top</param>
    public void Circle(Vector3 middle, float radius, Quaternion? turn = null, float from = 0, float to = 365)
    {
        var turned = turn ?? Quaternion.identity;
        var pieces = Mathf.Clamp(Mathf.RoundToInt(Mathf.Abs(to - from) * Mathf.Deg2Rad * radius / Piece * 1.6f), 10, 120);
        Path(part => middle + turned * OnCircle(Mathf.Lerp(from, to, part)) * radius, pieces);
    }

    /// <summary>On a circle with a radius of 1, with the clock and from the top.</summary>
    public static Vector3 OnCircle(float angle) => new(Mathf.Sin(angle * Mathf.Deg2Rad), Mathf.Cos(angle * Mathf.Deg2Rad));

    /// <param name="head">In metres</param>
    public void Arrow(Vector3 from, Vector3 to, float head = .035f)
    {
        Line(from, to);
        Head(to, to - from, head);
    }

    public void Head(Vector3 tip, Vector3 direction, float size = .035f)
    {
        var gaps = _gaps;
        Solid();
        direction.Normalize();
        var aside = Vector3.Cross(direction, Vector3.forward);
        aside = aside.sqrMagnitude > .01f ? aside.normalized : Vector3.up;
        Line(tip - (direction - aside * .62f) * size, tip, tip - (direction + aside * .62f) * size);
        _gaps = gaps;
    }

    /// <summary>Numbers and the few letters that are the same in every language.</summary>
    /// <param name="middle">Of the whole word, at its foot</param>
    public void Write(string text, Vector3 middle, float height, Quaternion? turn = null)
    {
        var turned = turn ?? Quaternion.identity;
        var x = -text.Sum(SketchLetters.WidthOf) * height / 2;
        foreach (var letter in text)
        {
            foreach (var (isSmooth, points) in SketchLetters.StrokesOf(letter))
            {
                var places = points.Select(point => middle + turned * new Vector3(x + point.x * height, point.y * height)).ToArray();
                if (isSmooth)
                    Curve(places);
                else
                    Line(places);
            }

            x += SketchLetters.WidthOf(letter) * height;
        }
    }

    // --- Soft shapes ---

    /// <summary>A ball, with an outline from every side.</summary>
    public void Ball(Vector3 middle, float radius, Color wash, bool hasOutline = true)
    {
        var (rings, sides) = radius > .05f ? (20, 40) : (10, 18);
        var profile = Enumerable.Range(0, rings + 1).Select(ring => (Vector2)(OnCircle(180f * ring / rings) * radius)).ToArray();
        Turned(middle, Quaternion.identity, profile, wash, sides, hasOutline ? radius : 0, true);
    }

    /// <summary>What a potter makes: this outline goes round its own axis.</summary>
    /// <param name="profile">From the top to the foot: how far from the axis, and how high</param>
    /// <param name="roundness">The radius that its outline is drawn with. 0 for no outline</param>
    /// <param name="isClosed">Nobody can look inside</param>
    public void Turned(Vector3 middle, Quaternion turn, Vector2[] profile, Color wash, int sides = 36, float roundness = 0, bool isClosed = false)
    {
        var (start, duration) = Take(roundness > 0 ? 2 * Mathf.PI * roundness : .2f);
        var first = _part.Wash.Count;
        for (var i = 0; i < profile.Length; i++)
        {
            var slope = profile[Mathf.Min(i + 1, profile.Length - 1)] - profile[Mathf.Max(i - 1, 0)];
            var outward = new Vector2(-slope.y, slope.x).normalized;
            for (var side = 0; side <= sides; side++)
            {
                var around = Quaternion.AngleAxis(360f * side / sides, Vector3.up);
                _part.Wash.Add(
                    middle + turn * around * new Vector3(profile[i].x, profile[i].y),
                    turn * around * new Vector3(outward.x, outward.y),
                    wash, new Vector4(roundness, isClosed ? 1 : 0), TimesOf(start, duration), default);
            }
        }

        // First what faces away from the player, because they see that through the front
        var pieces = Enumerable.Range(0, sides).SelectMany(side => Enumerable.Range(0, profile.Length - 1).Select(ring => (side, ring)));
        foreach (var (side, ring) in pieces.OrderByDescending(piece => Outward(piece.side, piece.ring).z))
        {
            var corner = first + ring * (sides + 1) + side;
            _part.Wash.Square(corner, corner + 1, corner + sides + 2, corner + sides + 1);
        }

        Vector3 Outward(int side, int ring)
        {
            var slope = profile[ring + 1] - profile[ring];
            return turn * Quaternion.AngleAxis(360 * (side + .5f) / sides, Vector3.up) * new Vector3(-slope.y, slope.x).normalized;
        }
    }

    /// <summary>A flat shape without an outline. All its corners have to see the first one.</summary>
    public void Patch(Color wash, params Vector3[] corners)
    {
        var (start, duration) = Take(.2f);
        var first = _part.Wash.Count;
        var normal = Vector3.Cross(corners[1] - corners[0], corners[2] - corners[0]).normalized;
        foreach (var corner in corners)
            _part.Wash.Add(corner, normal, wash, default, TimesOf(start, duration), default);
        for (var i = 1; i < corners.Length - 1; i++)
            _part.Wash.Triangle(first, first + i, first + i + 1);
    }

    /// <summary>A flat ring, like those of Saturn.</summary>
    public void Band(Vector3 middle, Quaternion turn, float inner, float outer, Color wash)
    {
        Turned(middle, turn, new[] { new Vector2(inner, 0), new Vector2(outer, 0) }, wash, 72);
    }

    // --- How it gets there ---

    /// <summary>When the next line starts, and how long that takes.</summary>
    /// <param name="goesOn">The pen stays on the paper, so the line after this one only starts at its end</param>
    private (float Start, float Duration) Take(float length, bool goesOn = false)
    {
        var start = _next[_step];
        var duration = Mathf.Sqrt(length) * Slowness;
        _next[_step] = start + duration * (goesOn ? 1 : Overlap);
        _ends[_step] = Mathf.Max(_ends[_step], start + duration);
        return (start, duration);
    }

    private Vector4 TimesOf(float start, float duration) => new(start, duration, _step, _until);

    private void Stroke(Vector3[] points, bool goesOn = false)
    {
        var along = new float[points.Length];
        for (var i = 1; i < points.Length; i++)
            along[i] = along[i - 1] + Vector3.Distance(points[i - 1], points[i]);

        _strokes++;
        var length = along[^1];
        var (start, duration) = Take(length, goesOn);
        var times = TimesOf(start, duration);
        for (var i = 0; i < points.Length; i++)
            points[i] += Tremble(points[i], along[i] + start * 3);

        // First all edges, or the edge of a line would be over the end of another one
        AddRibbon(_part.Edges, points, along, length, times, true);
        AddRibbon(_part.Lines, points, along, length, times, false);
    }

    private static Vector3 Tremble(Vector3 point, float along)
    {
        var x = Mathf.PerlinNoise(along * TremblingSpeed, point.y * 3) - .5f;
        var y = Mathf.PerlinNoise(point.x * 3 + 9, along * TremblingSpeed) - .5f;
        return new Vector3(x, y) * (2 * Trembling);
    }

    private void AddRibbon(SketchMesh mesh, Vector3[] points, float[] along, float length, Vector4 times, bool isEdge)
    {
        // Dots are loose things, so those of two lines don't march next to each other
        var shift = _gaps.Length < 0 ? _strokes * .618f % 1 * -_gaps.Length : 0;
        var dashes = new Vector4(_gaps.Length, _gaps.Speed, isEdge ? 1 : 0, shift);
        var first = mesh.Count;
        // One more at both ends, because those are round
        for (var i = -1; i <= points.Length; i++)
        {
            var at = Mathf.Clamp(i, 0, points.Length - 1);
            var direction = (points[Mathf.Min(at + 1, points.Length - 1)] - points[Mathf.Max(at - 1, 0)]).normalized;
            var past = i < 0 ? -EndRoom : i == points.Length ? EndRoom : 0;
            for (var side = -1; side <= 1; side += 2)
                mesh.Add(points[at] + direction * past, direction, Ink, new Vector4(side, along[at] + past, length, Width), times, dashes);
        }

        for (var i = 0; i <= points.Length; i++)
            mesh.Square(first + 2 * i, first + 2 * i + 1, first + 2 * i + 3, first + 2 * i + 2);
    }

    private static Vector3[] Smooth(Vector3[] points, bool isClosed)
    {
        var smooth = new List<Vector3>();
        var pieces = isClosed ? points.Length : points.Length - 1;
        for (var i = 0; i < pieces; i++)
        {
            var (from, to) = (Point(i), Point(i + 1));
            var steps = Mathf.Max(3, Mathf.RoundToInt(Vector3.Distance(from, to) / Piece * 1.5f));
            for (var step = 0; step < steps; step++)
                smooth.Add(CatmullRom(Point(i - 1), from, to, Point(i + 2), (float)step / steps));
        }

        smooth.Add(Point(pieces));
        return smooth.ToArray();

        Vector3 Point(int i) => isClosed ? points[(i + points.Length) % points.Length] : points[Mathf.Clamp(i, 0, points.Length - 1)];
    }

    private static Vector3 CatmullRom(Vector3 before, Vector3 from, Vector3 to, Vector3 after, float part)
    {
        return .5f * (2 * from + (to - before) * part + (2 * before - 5 * from + 4 * to - after) * (part * part)
            + (3 * from - before - 3 * to + after) * (part * part * part));
    }

    /// <summary>Something that can move on its own.</summary>
    private class Part
    {
        public readonly Transform Transform;
        public readonly SketchMesh Edges = new();
        public readonly SketchMesh Lines = new();
        public readonly SketchMesh Wash = new();
        private readonly List<Mesh> _meshes = new();

        public Part(Transform transform) => Transform = transform;

        public void Finish(Material lineMaterial, Material washMaterial, float[] haste)
        {
            foreach (var layer in new[] { Wash, Edges, Lines })
                layer.Hurry(haste);
            Show("Wash", washMaterial, Wash);
            Show("Lines", lineMaterial, Edges, Lines);
        }

        public void Destroy()
        {
            foreach (var mesh in _meshes)
                Object.Destroy(mesh);
        }

        private void Show(string name, Material material, params SketchMesh[] layers)
        {
            if (layers.All(layer => layer.Count == 0))
                return;

            var mesh = SketchMesh.Join(name, layers);
            _meshes.Add(mesh);
            var thing = new GameObject(name) { layer = Transform.gameObject.layer };
            thing.transform.SetParent(Transform, false);
            thing.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = thing.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
    }
}
