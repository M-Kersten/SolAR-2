using System.Collections;
using UnityEngine;

/// <summary>
/// A folded map as high as a house. It stands on the ice around the deck, and it is empty where there is no good map. The player draws on it from
/// where they stand. When the drawing is done the paper goes away from there, like wet paint that spreads, and shows what is behind it.
/// </summary>
public class StandingMapView : MonoBehaviour
{
    // Of the picture that the lines are in. One line on a stone is .85 cm wide, and here everything is so many times as large
    private const float TimesStone = 6;
    private const int PictureWidth = 1536;

    /// <summary>In metres over the paper. From any place to the furthest corner.</summary>
    private const float FurthestCorner = 27;
    /// <summary>In parts of that. Paint that has just begun to spread is slow.</summary>
    private const float SlowStart = 1.9f;

    private const float CompleteDuration = 1.4f;
    /// <summary>What the sheet adds itself is not drawn as hard.</summary>
    private const float SoftLine = .45f;

    private static readonly int Drawing = Shader.PropertyToID("_Drawing");
    private static readonly int Front = Shader.PropertyToID("_Front");
    private static readonly int Paper = Shader.PropertyToID("_Paper");
    private static readonly int Pencil = Shader.PropertyToID("_Pencil");

    [SerializeField, Tooltip("Where the paper is folded, from the left to the right: X and Z in metres. The eyes of the painter are the origin")]
    private Vector2[] _folds;

    [SerializeField, Tooltip("Its lower and its upper edge, in metres from the eyes")]
    private Vector2 _edges = new(-3.4f, 5.4f);

    [SerializeField]
    private Renderer _paper;

    [SerializeField, Tooltip("The ice that it stands on, with its shadow")]
    private Renderer _ground;

    private MaterialPropertyBlock _shade;
    private Material _skin;
    private StoneDrawing _lines;
    private Skyline _skyline;
    private Vector2 _size;
    private Vector2 _last;
    private bool _isDrawing;

    /// <summary>There is no paper any more.</summary>
    public bool IsOpen { get; private set; }
    /// <summary>Of all lines, in metres.</summary>
    public float Length => _lines.Length * TimesStone;
    /// <summary>In metres.</summary>
    public float Width => _skyline.Width * _size.x;
    public bool IsEmpty => _lines.IsEmpty;
    public Texture2D Picture => _lines.Picture;

    private void Awake()
    {
        var width = 0f;
        for (var i = 1; i < _folds.Length; i++)
            width += Vector2.Distance(_folds[i - 1], _folds[i]);
        _size = new Vector2(width, _edges.y - _edges.x);
        _lines = new StoneDrawing(_size / TimesStone, PictureWidth);
        _skyline = new Skyline(Mathf.InverseLerp(_edges.x, _edges.y, 0));
        _skin = _paper.material;
        _skin.SetTexture(Drawing, _lines.Picture);
        _shade = new MaterialPropertyBlock();
        Stand();
    }

    private void OnDestroy()
    {
        _lines.Dispose();
        Destroy(_skin);
    }

    private void LateUpdate() => _lines.Print();

    /// <summary>A new sheet, at once.</summary>
    public void Stand()
    {
        Clear();
        _skin.SetFloat(Pencil, 1);
        IsOpen = false;
        ShowFront(Vector2.zero, 0);
    }

    /// <summary>The paper is gone, at once. The lines stay, because the mountains have them too.</summary>
    public void Skip()
    {
        IsOpen = true;
        ShowFront(Vector2.zero, 1);
    }

    /// <summary>Where a beam comes to the paper.</summary>
    /// <param name="place">From 0 to 1, from the lower left corner</param>
    public bool Find(Vector3 origin, Vector3 way, out Vector2 place)
    {
        origin = transform.InverseTransformPoint(origin);
        way = transform.InverseTransformDirection(way);
        var isFound = Cross(origin, way, out var x, out var distance);
        place = new Vector2(x, (origin.y + way.y * distance - _edges.x) / _size.y);
        return isFound && place.y is > 0 and < 1;
    }

    public Vector3 PlaceOn(Vector2 place)
    {
        var along = Mathf.Clamp01(place.x) * (_folds.Length - 1);
        var fold = Mathf.Min((int)along, _folds.Length - 2);
        var flat = Vector2.Lerp(_folds[fold], _folds[fold + 1], along - fold);
        return transform.TransformPoint(new Vector3(flat.x, Mathf.LerpUnclamped(_edges.x, _edges.y, place.y), flat.y));
    }

    /// <summary>Where the skyline is for somebody who looks in this direction.</summary>
    /// <param name="eyes">From the eyes of the painter</param>
    /// <param name="way">Flat, and 1 metre long</param>
    /// <param name="x">From 0 to 1 over the paper, and past its ends when there is no paper in this direction</param>
    /// <param name="distance">To the paper, in metres</param>
    /// <returns>How many metres it goes up in every metre</returns>
    public float SlopeAt(Vector3 eyes, Vector3 way, out float x, out float distance)
    {
        if (!Cross(eyes, way, out x, out distance))
        {
            // Beside it, on the same side of the player as the end that is closest
            var isLeft = Vector3.Dot(way, Flat(_folds[0]) - eyes) > Vector3.Dot(way, Flat(_folds[^1]) - eyes);
            var end = Flat(isLeft ? _folds[0] : _folds[^1]) - eyes;
            distance = new Vector2(end.x, end.z).magnitude;
            x = isLeft ? 0 : 1;
        }

        return (HeightOf(_skyline.HeightAt(x)) - eyes.y) / distance;
    }

    /// <summary>In metres from the eyes of the painter.</summary>
    public float HeightOf(float y) => Mathf.LerpUnclamped(_edges.x, _edges.y, y);

    public float PlaceOfHeight(float height) => (height - _edges.x) / _size.y;

    /// <summary>The pencil is here. When it was already on the paper there is a line now.</summary>
    /// <returns>How long that line is, in metres</returns>
    public float Draw(Vector2 place, float strength = 1)
    {
        var before = _isDrawing ? _last : place;
        _isDrawing = true;
        _last = place;
        _skyline.Draw(before, place);
        _lines.Draw(place, strength);
        return Vector2.Scale(place - before, _size).magnitude;
    }

    /// <summary>The pencil goes up.</summary>
    public void Lift()
    {
        _isDrawing = false;
        _lines.Lift();
    }

    public void Clear()
    {
        Lift();
        _lines.Clear();
        _skyline.Clear();
    }

    /// <summary>
    /// Low hills where nobody drew anything. The skyline is there at once, and the lines run over the paper to both sides.
    /// </summary>
    public IEnumerator Complete()
    {
        Lift();
        var pieces = _skyline.Complete();
        for (var time = 0f; time < CompleteDuration; time += Time.deltaTime)
        {
            var from = time / CompleteDuration;
            var to = Mathf.Min(1, (time + Time.deltaTime) / CompleteDuration);
            foreach (var piece in pieces)
            {
                // A few steps, because the hills go up and down in between
                const int steps = 4;
                for (var i = 0; i <= steps; i++)
                {
                    var x = Mathf.Lerp(piece.From, piece.To, Mathf.SmoothStep(0, 1, Mathf.Lerp(from, to, i / (float)steps)));
                    _lines.Draw(new Vector2(x, _skyline.HeightAt(x)), SoftLine);
                }

                _lines.Lift();
            }

            yield return null;
        }
    }

    /// <summary>The paper goes away.</summary>
    /// <param name="from">Where that starts, from 0 to 1</param>
    public IEnumerator Open(Vector2 from, float duration)
    {
        IsOpen = true;
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            ShowFront(from, time / duration);
            yield return null;
        }

        ShowFront(from, 1);
    }

    /// <summary>A new sheet comes from all sides, and the last hole is here.</summary>
    public IEnumerator Close(Vector2 at, float duration)
    {
        // The lines themselves stay until it is there, because the mountains still have them
        _skin.SetFloat(Pencil, 0);
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            ShowFront(at, 1 - time / duration);
            yield return null;
        }

        Stand();
    }

    /// <param name="passed">From 0 to 1: how much of the paper is gone</param>
    private void ShowFront(Vector2 from, float passed)
    {
        var place = Vector2.Scale(from, _size);
        _skin.SetVector(Front, new Vector4(place.x, place.y, passed > 0 ? Mathf.Pow(passed, SlowStart) * FurthestCorner : -9, 0));
        _paper.enabled = passed < 1;
        _shade.SetFloat(Paper, 1 - Mathf.SmoothStep(0, 1, passed * 1.6f));
        _ground.SetPropertyBlock(_shade);
    }

    /// <summary>The part of the paper in this direction, seen from above.</summary>
    private bool Cross(Vector3 origin, Vector3 way, out float x, out float distance)
    {
        distance = float.MaxValue;
        x = 0;
        for (var i = 0; i + 1 < _folds.Length; i++)
        {
            var side = _folds[i + 1] - _folds[i];
            var start = _folds[i] - new Vector2(origin.x, origin.z);
            var across = way.x * side.y - way.z * side.x;
            if (Mathf.Abs(across) < 1e-6f)
                continue;

            var away = (start.x * side.y - start.y * side.x) / across;
            var along = (start.x * way.z - start.y * way.x) / across;
            if (away <= 0 || away > distance || along is < 0 or > 1)
                continue;

            distance = away;
            x = (i + along) / (_folds.Length - 1);
        }

        return distance < float.MaxValue;
    }

    private static Vector3 Flat(Vector2 fold) => new(fold.x, 0, fold.y);
}
