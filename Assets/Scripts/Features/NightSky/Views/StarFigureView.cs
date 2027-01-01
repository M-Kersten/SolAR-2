using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// Somebody who is a constellation: a few stars on the parts of their body, thin lines between those, and their own shape in
/// starlight around it. The stars sit on parts that move, so the constellation moves along with them.
/// </summary>
[DefaultExecutionOrder(180)]
public class StarFigureView : MonoBehaviour
{
    // In degrees
    private const float LineWidth = .2f;
    /// <summary>In a star atlas the lines stop just before a star.</summary>
    private const float GapAroundStar = .28f;

    /// <summary>How much of the time the stars need. After that the shape comes.</summary>
    private const float StarsUntil = .62f;
    private const float ShapeFrom = .4f;
    /// <summary>A new star is larger for a moment.</summary>
    private const float Pop = 1.1f;
    private const float GlowSpeed = 5;
    private const float LineLight = .3f;

    private static readonly int Middle = Shader.PropertyToID("_Middle");
    private static readonly int Right = Shader.PropertyToID("_Right");
    private static readonly int Up = Shader.PropertyToID("_Up");
    private static readonly int Reveal = Shader.PropertyToID("_Reveal");
    private static readonly int Glow = Shader.PropertyToID("_Glow");

    [SerializeField]
    private StarPenView _pen;

    [SerializeField, Tooltip("From the first one on: each star has a line to one that comes before it")]
    private Star[] _stars = { };

    [SerializeField, Tooltip("From the middle to the edge of the shape, in metres, for how it comes out of the dark")]
    private float _radius = 5;

    [SerializeField, Tooltip("Of the stars and the lines")]
    private Color _ink = Color.white;

    private PlayerRig _playerRig;
    private MaterialPropertyBlock _look;
    private Renderer[] _shapes = { };
    private Transform[] _parts;
    /// <summary>How many lines there are between a star and the first one.</summary>
    private int[] _depths;
    private float _deepest;
    private float _glow;

    /// <summary>From 0 to 1: how much of them is there.</summary>
    public float Shown { get; set; }

    /// <summary>From 0 to 1: brighter for a while, for example for who talks.</summary>
    public float Brightness { get; set; }

    /// <summary>For something else that this view knows about, like the eyes of the robot.</summary>
    public event Action<MaterialPropertyBlock> OnDraw;

    /// <summary>Where the first star comes. A spark flies there.</summary>
    public Vector3 FirstStar => PlaceOf(0);

    /// <param name="parts">Everything that the names of the stars can be about</param>
    /// <param name="shapes">Their shape in starlight</param>
    public void Draw(IEnumerable<Transform> parts, Renderer[] shapes)
    {
        _playerRig = App.Get<PlayerRig>();
        _look ??= new MaterialPropertyBlock();
        var byName = new Dictionary<string, Transform>();
        foreach (var part in parts)
            byName.TryAdd(part.name, part);
        _parts = _stars.Select(star => byName[star.Part]).ToArray();
        _shapes = shapes;
        _depths = new int[_stars.Length];
        for (var i = 1; i < _stars.Length; i++)
            _depths[i] = _depths[_stars[i].From] + 1;
        _deepest = _depths.Max();
    }

    /// <summary>After everybody has moved, and before the pen.</summary>
    private void LateUpdate()
    {
        if (_parts == null)
            return;

        _glow = Mathf.Lerp(_glow, Brightness, Smoothing.Step(GlowSpeed));
        var isShown = Shown > 0;
        foreach (var shape in _shapes)
            shape.enabled = isShown;
        if (!isShown)
            return;

        DrawShape();
        for (var i = 0; i < _stars.Length; i++)
            DrawStar(i);
    }

    private void DrawShape()
    {
        // As the player sees it, because the light on everybody comes from the same side
        var sight = Quaternion.LookRotation(transform.position - _playerRig.Camera.transform.position);
        _look.SetVector(Middle, transform.position);
        _look.SetVector(Right, sight * Vector3.right / _radius);
        _look.SetVector(Up, sight * Vector3.up / _radius);
        _look.SetFloat(Reveal, Mathf.InverseLerp(ShapeFrom, 1, Shown));
        _look.SetFloat(Glow, _glow);
        OnDraw?.Invoke(_look);
        foreach (var shape in _shapes)
            shape.SetPropertyBlock(_look);
    }

    /// <summary>The line comes first, and the star is at the end of it. All lines grow at the same time, from the first star on.</summary>
    private void DrawStar(int index)
    {
        var star = _stars[index];
        var age = Mathf.InverseLerp(0, StarsUntil, Shown) * (_deepest + 1.6f) - _depths[index];
        if (age <= 0)
            return;

        var place = PlaceOf(index);
        var light = 1 + .8f * _glow;
        var grown = Mathf.Clamp01(age);
        if (index > 0)
            DrawLine(PlaceOf(star.From), place, Mathf.SmoothStep(0, 1, grown), light);
        // The first one has no line to wait for
        var lit = index == 0 ? grown : Mathf.InverseLerp(.8f, 1.6f, age);
        var pop = 1 + Pop * Mathf.Sin(Mathf.Clamp01(lit) * Mathf.PI);
        if (lit > 0)
            _pen.Dot(place, star.Size * pop, Color.Lerp(_ink, Color.white, .6f) * (lit * light));
    }

    private void DrawLine(Vector3 from, Vector3 to, float grown, float light)
    {
        var length = Vector3.Distance(from, to);
        var gap = Vector3.Distance(from, _playerRig.Camera.transform.position) * Mathf.Tan(GapAroundStar * Mathf.Deg2Rad);
        if (length < gap * 2.5f)
            return;

        var direction = (to - from) / length;
        var start = from + direction * gap;
        _pen.Line(start, Vector3.Lerp(start, to - direction * gap, grown), LineWidth, _ink * (LineLight * light));
    }

    private Vector3 PlaceOf(int index) => _parts[index].TransformPoint(_stars[index].Place);

    /// <summary>A star on a part of somebody.</summary>
    [Serializable]
    public struct Star
    {
        [Tooltip("The name of the part that it moves with")]
        public string Part;
        [Tooltip("Where it is on that part")]
        public Vector3 Place;
        [Tooltip("In degrees, with its glow")]
        public float Size;
        [Tooltip("The number of the star that the line comes from. That one has to be earlier in the list")]
        public int From;
    }
}
