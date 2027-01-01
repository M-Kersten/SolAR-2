using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A loose sheet on the rings of the passport. It lies on the pad, goes over the top when the player turns it, and then
/// hangs behind the case. A lower corner can curl up, and a page of two halves folds together with the case. What is printed on it
/// comes from StoryPrints, MapPrints or PassportPrints.
/// </summary>
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class PaperSheet : MonoBehaviour
{
    /// <summary>In one half.</summary>
    private const int Columns = 8;
    private const int Rows = 44;
    /// <summary>A sheet that is wider than this has two halves.</summary>
    private const float WidestHalf = .15f;
    /// <summary>So much of it is bent when it is folded.</summary>
    private const float FoldWidth = .001f;

    // Along Z, away from the player
    private const float DepthOnPad = .0052f;
    private const float DepthOverRings = -.0026f;

    // How the sheet moves while it turns from 0 to 1
    private const float AroundRingsUntil = .62f;
    private const float OverEdgeFrom = .42f;
    private const float Lag = 1.15f;
    private const float LagUntil = .75f;
    /// <summary>Halfway the air holds it back, so it bends more.</summary>
    private const float MoreLag = .35f;
    /// <summary>When the free end comes up, the page is loose from here on. As a part of its height.</summary>
    private const float LooseFrom = .75f;
    // It hangs over the edge of the case: how far from the rings the bend starts, and how long the bend is
    private const float StraightPart = .0195f;
    private const float BentPart = .0085f * Mathf.PI;

    // The corner that curls up
    private const float CurlFrom = .55f;
    private const float CurlWidth = .058f;
    private static readonly Vector2 CurlReach = new(.012f, .021f);

    /// <summary>Of a new line, until its ink is dry. In seconds</summary>
    private const float WetDuration = 1.6f;

    private static readonly int Pages = Shader.PropertyToID("_Pages");
    private static readonly int Page = Shader.PropertyToID("_PageOnSheet");
    private static readonly int NextPage = Shader.PropertyToID("_NextPageOnSheet");
    private static readonly int Change = Shader.PropertyToID("_Change");
    private static readonly int StampPicture = Shader.PropertyToID("_Stamp");
    private static readonly int StampAngle = Shader.PropertyToID("_StampAngle");
    private static readonly int StampInk = Shader.PropertyToID("_StampInk");
    private static readonly int Wet = Shader.PropertyToID("_Wet");
    private static readonly int StampShade = Shader.PropertyToID("_StampShade");
    private static readonly int NewStop = Shader.PropertyToID("_NewStop");
    private static readonly int Size = Shader.PropertyToID("_Size");
    private static readonly int StampPlace = Shader.PropertyToID("_StampPlace");
    private static readonly int CirclePlace = Shader.PropertyToID("_CirclePlace");
    private static readonly int CircleDrawn = Shader.PropertyToID("_CircleDrawn");

    [SerializeField, Tooltip("In metres")]
    private Vector2 _size = new(.116f, .154f);

    [SerializeField, Tooltip("The middle of the stamp, from the upper left corner in millimetres")]
    private Vector2 _stampPlace = new(58, 65);

    /// <summary>Of every column, from the middle of the sheet. There are two close together where it folds.</summary>
    private float[] _columns;
    private Vector3[] _points;
    private (float Turn, float Curl, int Side, float Lift) _shape;
    private float _fold;
    private Material _material;
    private Mesh _mesh;
    private Tween _drying;

    private void Awake()
    {
        _material = GetComponent<MeshRenderer>().material;
        _material.SetVector(Size, _size * 1000);
        _material.SetVector(StampPlace, new Vector4(_stampPlace.x, _size.y * 1000 - _stampPlace.y, _material.GetVector(StampPlace).z));
        _columns = MakeColumns();
        _points = new Vector3[(Rows + 1) * _columns.Length];
        _mesh = MakeMesh();
        GetComponent<MeshFilter>().sharedMesh = _mesh;
        Bend(0);
    }

    private void OnDestroy()
    {
        Destroy(_material);
        Destroy(_mesh);
    }

    /// <summary>In metres. A sheet that lies on another one, or they would be drawn through each other.</summary>
    public float Above { get; set; }

    /// <summary>Shows a page. The place is where it is on the sheet with all pages.</summary>
    public void Show(Texture pages, Vector4 page)
    {
        _drying.Kill();
        _material.SetTexture(Pages, pages);
        _material.SetVector(Page, page);
        _material.SetFloat(Change, 0);
        _material.SetFloat(StampInk, 0);
        _material.SetFloat(CircleDrawn, 0);
        _material.SetVector(NewStop, Vector4.zero);
    }

    /// <summary>Puts ink on the page.</summary>
    public void Stamp(Texture2D picture, float angle, bool isWet)
    {
        _material.SetTexture(StampPicture, picture);
        _material.SetFloat(StampAngle, angle);
        _material.SetFloat(StampInk, 1);
        _material.SetFloat(Wet, isWet ? 1 : 0);
    }

    /// <summary>The shadow of a stamp above the page. It shows how high that is.</summary>
    public void ShadeStamp(Vector3 stamp)
    {
        var place = transform.InverseTransformPoint(stamp);
        _material.SetVector(StampShade, new Vector4(place.x + _size.x / 2, place.y + _size.y, Mathf.Max(0, DepthOnPad - place.z), 1));
    }

    public void HideStampShade() => _material.SetVector(StampShade, Vector4.zero);

    /// <summary>
    /// Somebody writes who has answered: first the page makes room, and then the picture and the words come in wet ink, from left to
    /// right.
    /// </summary>
    /// <param name="nextPage">With the new answer</param>
    /// <param name="stop">The middle of its picture, from the upper left corner in millimetres</param>
    /// <param name="roomDuration">To make room, in seconds</param>
    /// <param name="duration">To write, in seconds</param>
    public Tween Write(Vector4 nextPage, Vector2 stop, float roomDuration, float duration)
    {
        _drying.Kill();
        _material.SetVector(NextPage, nextPage);
        var ink = new Vector4(stop.x, stop.y, 0, 1);
        _material.SetVector(NewStop, ink);
        _drying = DOTween.Sequence()
            .Append(DOVirtual.Float(0, 1, roomDuration, change => _material.SetFloat(Change, change)).SetEase(Ease.InOutSine))
            .Append(DOVirtual.Float(0, 1, duration, written =>
            {
                ink.z = written;
                _material.SetVector(NewStop, ink);
            }).SetEase(Ease.Linear))
            .Append(DOVirtual.Float(1, 0, WetDuration, wet =>
            {
                ink.w = wet;
                _material.SetVector(NewStop, ink);
            }).SetEase(Ease.InOutSine))
            .SetLink(gameObject);
        return _drying;
    }

    /// <summary>Where somebody draws a circle around something that can be pressed.</summary>
    /// <param name="middle">From the upper left corner, in millimetres</param>
    /// <param name="radius">To the side and up, in millimetres</param>
    public void PutCircle(Vector2 middle, Vector2 radius)
    {
        _material.SetVector(CirclePlace, new Vector4(middle.x, _size.y * 1000 - middle.y, radius.x, radius.y));
    }

    /// <summary>From 0 to 1: how much of the circle is drawn.</summary>
    public void DrawCircle(float drawn) => _material.SetFloat(CircleDrawn, drawn);

    /// <summary>The ink dries, and meanwhile the page changes into another one.</summary>
    public Tween Dry(Vector4 nextPage, float duration)
    {
        _drying.Kill();
        _material.SetVector(NextPage, nextPage);
        _drying = DOVirtual.Float(0, 1, duration, time =>
        {
            _material.SetFloat(Change, time);
            _material.SetFloat(Wet, 1 - time);
        }).SetEase(Ease.Linear).SetLink(gameObject);
        return _drying;
    }

    /// <summary>
    /// Gives the sheet its shape. It goes down from the rings in small steps, and every step has its own angle.
    /// </summary>
    /// <param name="turn">0 on the pad, 1 behind the case</param>
    /// <param name="curl">How far a corner is up, from 0 to 1</param>
    /// <param name="side">-1 for the left corner, 1 for the right one</param>
    /// <param name="lift">How far the loose end is up, in metres</param>
    public void Bend(float turn, float curl = 0, int side = 1, float lift = 0)
    {
        _shape = (turn, curl, side, lift);
        var up = Smooth(turn / AroundRingsUntil);
        var over = Smooth((turn - OverEdgeFrom) / (1 - OverEdgeFrom));
        var lag = Lag * Mathf.Sin(Mathf.PI * Mathf.Min(1, turn / LagUntil)) * (1 + MoreLag * Mathf.Sin(Mathf.PI * turn));
        var step = _size.y / Rows;
        var fold = Quaternion.Euler(0, _fold, 0);

        var y = 0f;
        var onPad = DepthOnPad - Above;
        var z = Mathf.Lerp(onPad, DepthOverRings, up * 1.6f);
        for (var row = 0; row <= Rows; row++)
        {
            var along = (float)row / Rows;
            var loose = Mathf.SmoothStep(0, 1, along / LooseFrom);
            for (var column = 0; column < _columns.Length; column++)
            {
                var x = _columns[column];
                var toCorner = 1.15f - (_size.x / 2 - x * side) / CurlWidth;
                var corner = curl * Mathf.Pow(Mathf.Max(0, toCorner), 1.6f)
                    * Mathf.Pow(Mathf.Max(0, (along - CurlFrom) / (1 - CurlFrom)), 2);
                var point = new Vector3(x, y + corner * CurlReach.x, z - corner * CurlReach.y - lift * loose);
                _points[row * _columns.Length + column] = _fold != 0 && x < 0 ? fold * point : point;
            }

            var bend = Mathf.Clamp01((row * step - StraightPart) / BentPart);
            var angle = Mathf.PI * up - lag * along + Mathf.PI * over * bend;
            y -= Mathf.Cos(angle) * step;
            z -= Mathf.Sin(angle) * step;
            // The loose end stays behind, but not in the pad
            if (turn < OverEdgeFrom)
                z = Mathf.Min(z, onPad);
        }

        _mesh.SetVertices(_points);
        _mesh.RecalculateNormals();
        _mesh.RecalculateBounds();
    }

    private static float Smooth(float time) => DOVirtual.EasedValue(0, 1, Mathf.Clamp01(time), Ease.InOutCubic);

    /// <summary>The left half goes along with the case. 0 is flat, and at -180 it lies on the right half.</summary>
    public void Fold(float angle)
    {
        if (angle == _fold)
            return;

        _fold = angle;
        Bend(_shape.Turn, _shape.Curl, _shape.Side, _shape.Lift);
    }

    /// <summary>Where something is that hangs on this sheet, and how it is turned. For a child of the sheet.</summary>
    /// <param name="place">From the upper left corner, in millimetres</param>
    public Pose PoseAt(Vector2 place)
    {
        var x = place.x / 1000 - _size.x / 2;
        var column = 0;
        while (column < _columns.Length - 2 && _columns[column + 1] < x)
            column++;
        var row = Mathf.Clamp(Mathf.FloorToInt(place.y / 1000 / _size.y * Rows), 0, Rows - 1);
        var corner = row * _columns.Length + column;
        var right = _points[corner + 1] - _points[corner];
        var down = _points[corner + _columns.Length] - _points[corner];
        var point = _points[corner]
            + right * Mathf.InverseLerp(_columns[column], _columns[column + 1], x)
            + down * (place.y / 1000 / _size.y * Rows - row);
        var rotation = Quaternion.LookRotation(Vector3.Cross(right, -down), -down);
        return new Pose(point, rotation);
    }

    private float[] MakeColumns()
    {
        var half = _size.x / 2;
        if (_size.x < WidestHalf)
            return Enumerable.Range(0, Columns + 1).Select(column => Mathf.Lerp(-half, half, (float)column / Columns)).ToArray();

        var right = Enumerable.Range(0, Columns + 1).Select(column => Mathf.Lerp(FoldWidth / 2, half, (float)column / Columns)).ToArray();
        return right.Reverse().Select(x => -x).Concat(right).ToArray();
    }

    private Mesh MakeMesh()
    {
        var across = _columns.Length;
        var places = new Vector2[(Rows + 1) * across];
        for (var i = 0; i < places.Length; i++)
            places[i] = new Vector2(_columns[i % across] / _size.x + .5f, 1 - (float)(i / across) / Rows);

        var triangles = new int[Rows * (across - 1) * 6];
        var corner = 0;
        for (var row = 0; row < Rows; row++)
        {
            for (var column = 0; column < across - 1; column++)
            {
                var topLeft = row * across + column;
                var bottomLeft = topLeft + across;
                triangles[corner++] = topLeft;
                triangles[corner++] = topLeft + 1;
                triangles[corner++] = bottomLeft;
                triangles[corner++] = bottomLeft;
                triangles[corner++] = topLeft + 1;
                triangles[corner++] = bottomLeft + 1;
            }
        }

        var mesh = new Mesh { name = "PaperSheet", vertices = new Vector3[places.Length], uv = places, triangles = triangles };
        mesh.MarkDynamic();
        return mesh;
    }
}
