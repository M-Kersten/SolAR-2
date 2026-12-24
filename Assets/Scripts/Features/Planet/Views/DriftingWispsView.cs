using System;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// Loose wisps of cloud that drift past the player from left to right. They come and go softly, and always turn to the player.
/// </summary>
public class DriftingWispsView : MonoBehaviour
{
    private const float FadeDistance = 3;
    private const float BobHeight = .15f;
    private const float BobSpeed = .12f;
    private const int Kinds = 4;

    private static readonly int WispProperty = Shader.PropertyToID("_Wisp");

    [SerializeField]
    private Mesh _quad;

    [SerializeField, Tooltip("Needs GPU instancing")]
    private Material _material;

    [SerializeField, Tooltip("Wisps in each area")]
    private int _count = 6;

    [SerializeField, Tooltip("Where they drift, from the middle of the floor. Keep them away from the deck, or it cuts them in two")]
    private Bounds[] _areas;

    [SerializeField, Tooltip("Smallest and largest width in metres")]
    private Vector2 _size = new(2, 4.5f);

    [SerializeField, Tooltip("Slowest and fastest, in metres per second")]
    private Vector2 _speed = new(.06f, .14f);

    [SerializeField, Tooltip("Thinnest and thickest")]
    private Vector2 _thickness = new(.35f, .8f);

    private Wisp[] _wisps;
    private float[] _distances;
    private Matrix4x4[] _places;
    private Vector4[] _looks;
    private MaterialPropertyBlock _properties;
    private Transform _head;

    private void Awake()
    {
        _head = App.Get<PlayerRig>().Camera.transform;
        _wisps = new Wisp[_areas.Length * _count];
        _distances = new float[_wisps.Length];
        _places = new Matrix4x4[_wisps.Length];
        _looks = new Vector4[_wisps.Length];
        _properties = new MaterialPropertyBlock();
        for (var i = 0; i < _wisps.Length; i++)
            _wisps[i] = CreateWisp(_areas[i / _count], i);
    }

    private void Update()
    {
        for (var i = 0; i < _wisps.Length; i++)
        {
            _wisps[i].Position = transform.TransformPoint(PlaceOf(_wisps[i]));
            _distances[i] = -(_wisps[i].Position - _head.position).sqrMagnitude;
        }

        // See-through things have to be drawn from far to near
        Array.Sort(_distances, _wisps);
        for (var i = 0; i < _wisps.Length; i++)
        {
            var wisp = _wisps[i];
            _places[i] = Matrix4x4.TRS(wisp.Position, Quaternion.LookRotation(wisp.Position - _head.position), wisp.Size);
            _looks[i] = new Vector4(wisp.Kind % 2, wisp.Kind / 2, wisp.Thickness * VisiblePart(wisp));
        }

        _properties.SetVectorArray(WispProperty, _looks);
        var parameters = new RenderParams(_material) { matProps = _properties, worldBounds = new Bounds(transform.position, Vector3.one * 60) };
        Graphics.RenderMeshInstanced(parameters, _quad, 0, _places);
    }

    private Wisp CreateWisp(Bounds area, int number)
    {
        // Spread evenly from left to right, so there is never a crowd or a long wait
        var along = (number % _count + Random.value) / _count;
        var size = Random.Range(_size.x, _size.y);
        return new Wisp
        {
            Area = area,
            Start = area.min + Vector3.Scale(area.size, new Vector3(along, Random.value, Random.value)),
            Speed = Random.Range(_speed.x, _speed.y),
            Size = new Vector3(size, size * Random.Range(.8f, 1.1f), 1),
            Thickness = Random.Range(_thickness.x, _thickness.y),
            Kind = number % Kinds
        };
    }

    private static Vector3 PlaceOf(Wisp wisp)
    {
        var place = wisp.Start;
        place.x = wisp.Area.min.x + Mathf.Repeat(place.x - wisp.Area.min.x + wisp.Speed * Time.time, wisp.Area.size.x);
        place.y += BobHeight * Mathf.Sin(Time.time * BobSpeed + wisp.Start.x);
        return place;
    }

    /// <summary>They come up at the left side and dissolve at the right side.</summary>
    private float VisiblePart(Wisp wisp)
    {
        var place = transform.InverseTransformPoint(wisp.Position).x;
        return Mathf.Clamp01(Mathf.Min(place - wisp.Area.min.x, wisp.Area.max.x - place) / FadeDistance);
    }

    private struct Wisp
    {
        public Bounds Area;
        public Vector3 Start;
        public Vector3 Position;
        public float Speed;
        public Vector3 Size;
        public float Thickness;
        public int Kind;
    }
}
