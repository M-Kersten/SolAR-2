using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// An animal that the player drew with one line of light. It gets a body: as high as the drawing is everywhere, and round, so that it
/// looks real from every side. Its head is where the drawing is widest. Then it swims around the deck, and out into the dark and back.
/// </summary>
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class WaterAnimalView : MonoBehaviour
{
    // The body: rings from its tail to its head
    private const int Rings = 30;
    private const int Around = 14;
    private const float Flatness = .42f;
    private const float ThinnestBody = .012f;
    private const int Smoothings = 2;

    // Its eyes, as a part of the body there
    private const float EyePlace = .20f;
    private const float EyeHeight = .24f;
    private const float EyeSize = .30f;
    private const float SmallestEye = .016f;
    private const float LargestEye = .055f;

    // The shader knows by these numbers what it draws
    private const float LineKind = 0;
    private const float BodyKind = 1;
    private const float EyeKind = 2;

    // In metres, and per second
    private const float ShortestAnimal = .45f;
    private const float LongestAnimal = 1.05f;
    private const float Speed = .34f;
    private const float SpeedUp = .22f;
    /// <summary>Between the rail and the nearest ice.</summary>
    private const float CloseBy = 2.55f;
    private const float FarAway = 7.5f;
    /// <summary>In degrees: only there is no ice in the way of an animal that swims out.</summary>
    private const float OpenWater = 24;
    private const float Turning = 1.6f;
    private const float Wandering = .28f;
    private const float FadeDuration = 5;

    private const float WakeDuration = 1.6f;
    private const float BlinkDuration = .16f;
    private const float LongestStare = 5;

    private static readonly int Color = Shader.PropertyToID("_Color");
    private static readonly int Life = Shader.PropertyToID("_Life");
    private static readonly int Shown = Shader.PropertyToID("_Shown");
    private static readonly int Blink = Shader.PropertyToID("_Blink");
    private static readonly int Length = Shader.PropertyToID("_Length");
    private static readonly int Number = Shader.PropertyToID("_Number");

    private readonly List<Vector3> _places = new();
    private readonly List<Vector3> _directions = new();
    private readonly List<Vector4> _shapes = new();
    private readonly List<int> _corners = new();

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _look;
    private Mesh _mesh;
    private float _life;
    private float _shown = 1;
    private float _speed;
    private float _size = 1;
    private float _goalSize = 1;
    private float _blinkAt;
    private float _number;
    private float _bodyLength = 1;
    // Around the deck, seen from its middle
    private float _yaw;
    private float _distance;
    private float _height;
    private float _side = 1;
    private Vector3 _center;
    private Transform _around;
    private bool _isLeaving;

    /// <summary>It swims by itself.</summary>
    public bool IsAlive { get; private set; }

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _look = new MaterialPropertyBlock();
        _mesh = new Mesh { name = "Water animal" };
        _mesh.MarkDynamic();
        GetComponent<MeshFilter>().sharedMesh = _mesh;
    }

    private void OnDestroy() => Destroy(_mesh);

    /// <summary>Only a line, as long as the player draws.</summary>
    /// <param name="line">In metres, to the right and up in the plane that it is drawn in</param>
    public void Draw(IReadOnlyList<Vector2> line, Color color, float number)
    {
        _number = number;
        _look.SetColor(Color, color);
        Clear();
        AddLine(line, Vector2.zero, 0);
        Build();
        ShowLook();
    }

    /// <summary>It gets a body and eyes, and starts to swim.</summary>
    /// <param name="line">The same as when it was drawn</param>
    /// <param name="around">The middle of the deck, as high as the eyes of the player</param>
    public void Wake(IReadOnlyList<Vector2> line, Transform around)
    {
        var (low, high) = (line.Aggregate(Vector2.Min), line.Aggregate(Vector2.Max));
        var middle = (low + high) / 2;
        _bodyLength = Mathf.Max(.05f, high.x - low.x);
        var body = BodyOf(line, low.x, _bodyLength);
        // The head is at the side where most of it is
        var weight = body.Select(ring => ring.y * ring.y).ToArray();
        var head = weight.Select((heavy, i) => heavy * (i - (Rings - 1) / 2f)).Sum() >= 0 ? 1 : -1;

        Clear();
        AddLine(line, middle, head);
        AddBody(body, middle.y, head);
        AddEyes(body, middle.y, head);
        Build();

        // From now on its own Z is ahead, and the plane that it was drawn in is its side
        var plane = transform;
        _around = around;
        var place = plane.TransformPoint(middle);
        plane.SetPositionAndRotation(place, Quaternion.LookRotation(plane.right * head, plane.up));
        var seen = around.InverseTransformPoint(place);
        (_yaw, _distance, _height) = (Mathf.Atan2(seen.x, seen.z) * Mathf.Rad2Deg, new Vector2(seen.x, seen.z).magnitude, seen.y);
        _side = head;
        _goalSize = Mathf.Clamp(_bodyLength, ShortestAnimal, LongestAnimal) / _bodyLength;
        _blinkAt = Time.time + WakeDuration * .55f;
        IsAlive = true;
    }

    /// <summary>It swims away into the dark, and is gone.</summary>
    public void Leave() => _isLeaving = true;

    private void Update()
    {
        if (!IsAlive)
            return;

        _life = Mathf.MoveTowards(_life, 1, Time.deltaTime / WakeDuration);
        _size = Mathf.Lerp(_size, _goalSize, Smoothing.Step(.8f) * _life);
        transform.localScale = Vector3.one * _size;
        if (_life >= 1)
            Swim();

        if (_isLeaving)
        {
            _shown -= Time.deltaTime / FadeDuration;
            if (_shown <= 0)
            {
                Destroy(gameObject);
                return;
            }
        }

        ShowLook();
    }

    private void Swim()
    {
        _speed = Mathf.MoveTowards(_speed, Speed, SpeedUp * Time.deltaTime);
        var wave = Time.time * Wandering + _number * 2.4f;
        // Only straight ahead it can go far away. On its way back it is already close by before it gets to the ice
        var open = Mathf.Clamp01(1 - Mathf.Abs(Mathf.DeltaAngle(_yaw, 2)) / OpenWater);
        var goal = Mathf.Lerp(CloseBy, FarAway, open * (.5f + .5f * Mathf.Sin(wave)));
        var outward = Mathf.Clamp((goal - _distance) * .5f, -.7f, .7f);
        var ahead = Mathf.Sqrt(1 - outward * outward);
        _distance += outward * _speed * Time.deltaTime;
        _yaw += _side * ahead * _speed / _distance * Mathf.Rad2Deg * Time.deltaTime;
        var height = .10f + .42f * Mathf.Sin(wave * .73f + 1) + .12f * _number % .5f;
        var climb = Mathf.Clamp((height - _height) * .5f, -.25f, .25f);
        _height += climb * _speed * Time.deltaTime;

        var outside = Quaternion.Euler(0, _yaw, 0) * Vector3.forward;
        var way = Vector3.Cross(Vector3.up, outside) * (_side * ahead) + outside * outward + Vector3.up * climb;
        var place = outside * _distance + Vector3.up * _height;
        transform.position = _around.TransformPoint(place);
        var turn = Quaternion.LookRotation(_around.TransformDirection(way), Vector3.up);
        transform.rotation = Quaternion.Slerp(transform.rotation, turn, Smoothing.Step(Turning));
    }

    private void ShowLook()
    {
        var closing = Mathf.Abs(Time.time - _blinkAt) / BlinkDuration;
        if (Time.time > _blinkAt + BlinkDuration)
            _blinkAt = Time.time + Random.Range(.3f, LongestStare);
        _look.SetFloat(Blink, IsAlive ? Mathf.Clamp01(closing) * Mathf.Clamp01(_life * 3 - 1) : 0);
        _look.SetFloat(Life, Mathf.SmoothStep(0, 1, _life));
        _look.SetFloat(Shown, _shown);
        _look.SetFloat(Length, _bodyLength);
        _look.SetFloat(Number, _number);
        _renderer.SetPropertyBlock(_look);
    }

    /// <summary>For every ring from left to right: the middle of the drawing there, and half of its height.</summary>
    private static Vector2[] BodyOf(IReadOnlyList<Vector2> line, float left, float length)
    {
        var body = new Vector2[Rings];
        for (var ring = 0; ring < Rings; ring++)
        {
            // Not at the very ends, because there is only a point
            var place = left + length * Mathf.Lerp(.004f, .996f, ring / (Rings - 1f));
            var (low, high) = (float.MaxValue, float.MinValue);
            for (var i = 1; i < line.Count; i++)
            {
                var (from, to) = (line[i - 1], line[i]);
                if ((from.x - place) * (to.x - place) > 0)
                    continue;

                var y = Mathf.Abs(to.x - from.x) < 1e-5f ? to.y : Mathf.Lerp(from.y, to.y, (place - from.x) / (to.x - from.x));
                (low, high) = (Mathf.Min(low, y), Mathf.Max(high, y));
            }

            body[ring] = low > high ? ring > 0 ? body[ring - 1] : Vector2.zero : new Vector2((low + high) / 2, Mathf.Max(ThinnestBody, (high - low) / 2));
        }

        for (var time = 0; time < Smoothings; time++)
        {
            var rough = body.ToArray();
            for (var ring = 1; ring < Rings - 1; ring++)
                body[ring] = (rough[ring - 1] + 2 * rough[ring] + rough[ring + 1]) / 4;
        }

        return body;
    }

    private void Clear()
    {
        _places.Clear();
        _directions.Clear();
        _shapes.Clear();
        _corners.Clear();
    }

    /// <param name="head">1 when the head is at the right side of the drawing, -1 when it is at the left. 0 for a line that is still being drawn, and that stays flat</param>
    private void AddLine(IReadOnlyList<Vector2> line, Vector2 middle, int head)
    {
        var along = 0f;
        for (var i = 0; i < line.Count; i++)
        {
            var way = line[Mathf.Min(i + 1, line.Count - 1)] - line[Mathf.Max(i - 1, 0)];
            if (i > 0)
                along += Vector2.Distance(line[i - 1], line[i]);
            for (var side = -1; side <= 1; side += 2)
                Add(InBody(line[i] - middle), InBody(way), new Vector4(LineKind, side, along, 0));
            if (i > 0)
                AddSquare(_places.Count - 4, _places.Count - 3, _places.Count - 1, _places.Count - 2);
        }

        Vector3 InBody(Vector2 flat) => head != 0 ? new Vector3(0, flat.y, flat.x * head) : flat;
    }

    private void AddBody(IReadOnlyList<Vector2> body, float middle, int head)
    {
        var first = _places.Count;
        for (var ring = 0; ring < Rings; ring++)
        {
            var along = AlongOf(ring, head);
            for (var i = 0; i <= Around; i++)
            {
                var angle = i * 2 * Mathf.PI / Around;
                var (sin, cos) = (Mathf.Sin(angle), Mathf.Cos(angle));
                var high = body[ring].y;
                Add(new Vector3(cos * high * Flatness, body[ring].x - middle + sin * high, along), new Vector3(cos, sin * Flatness, 0).normalized,
                    new Vector4(BodyKind, i / (float)Around, 0, 0));
                if (ring == 0 || i == 0)
                    continue;

                var last = first + ring * (Around + 1) + i;
                if (head > 0)
                    AddSquare(last, last - 1, last - Around - 2, last - Around - 1);
                else
                    AddSquare(last, last - Around - 1, last - Around - 2, last - 1);
            }
        }
    }

    private void AddEyes(IReadOnlyList<Vector2> body, float middle, int head)
    {
        var ring = Mathf.RoundToInt((Rings - 1) * (head > 0 ? 1 - EyePlace : EyePlace));
        var high = body[ring].y;
        var size = Mathf.Clamp(high * EyeSize, SmallestEye, LargestEye);
        for (var side = -1; side <= 1; side += 2)
        {
            var place = new Vector3(side * high * Flatness * .92f, body[ring].x - middle + high * EyeHeight, AlongOf(ring, head));
            foreach (var corner in new[] { new Vector2(-1, -1), new Vector2(-1, 1), new Vector2(1, 1), new Vector2(1, -1) })
                Add(place, Vector3.right * side, new Vector4(EyeKind, corner.x, corner.y, size));
            AddSquare(_places.Count - 4, _places.Count - 3, _places.Count - 2, _places.Count - 1);
        }
    }

    private float AlongOf(int ring, int head) => (ring / (Rings - 1f) - .5f) * _bodyLength * head;

    private void Add(Vector3 place, Vector3 direction, Vector4 shape)
    {
        _places.Add(place);
        _directions.Add(direction);
        _shapes.Add(shape);
    }

    /// <summary>One by one, because a line that is being drawn is built again many times per second.</summary>
    private void AddSquare(int a, int b, int c, int d)
    {
        _corners.Add(a);
        _corners.Add(b);
        _corners.Add(c);
        _corners.Add(a);
        _corners.Add(c);
        _corners.Add(d);
    }

    private void Build()
    {
        _mesh.Clear();
        _mesh.SetVertices(_places);
        _mesh.SetNormals(_directions);
        _mesh.SetUVs(0, _shapes);
        _mesh.SetTriangles(_corners, 0);
        // The shader bends it
        _mesh.RecalculateBounds();
        var bounds = _mesh.bounds;
        bounds.Expand(.8f);
        _mesh.bounds = bounds;
    }
}
