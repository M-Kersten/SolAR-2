using System;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// Loose wisps of cloud that drift past the player with the wind. They come and go softly, and always turn to the player.
/// </summary>
public class DriftingWispsView : MonoBehaviour
{
    private const float BobHeight = .15f;
    private const float BobSpeed = .12f;
    private const int Kinds = 4;
    /// <summary>With this much of a bank of clouds around the player nobody sees a loose wisp any more, so it isn't drawn.</summary>
    private const float HiddenAt = .5f;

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

    [SerializeField, Tooltip("Where the wind blows to, in degrees: 90 is to the right, 0 is straight ahead")]
    private float _heading = 90;

    [SerializeField, Tooltip("They come and go over this many metres, at both ends of their way through the area")]
    private float _fadeDistance = 3;

    [SerializeField, Tooltip("Thinnest and thickest")]
    private Vector2 _thickness = new(.35f, .8f);

    private Wisp[] _wisps;
    private float[] _distances;
    private Matrix4x4[] _places;
    private Vector4[] _looks;
    private MaterialPropertyBlock _properties;
    private Transform _head;
    private Vector3 _wind;
    /// <summary>With the wind, in metres, because the deck sails.</summary>
    private float _drift;
    private float _visible = 1;
    private float _farthest;

    private void Awake()
    {
        _head = App.Get<PlayerRig>().Camera.transform;
        _wisps = new Wisp[_areas.Length * _count];
        _distances = new float[_wisps.Length];
        _places = new Matrix4x4[_wisps.Length];
        _looks = new Vector4[_wisps.Length];
        _properties = new MaterialPropertyBlock();
        _wind = Quaternion.Euler(0, _heading, 0) * Vector3.forward;
        _farthest = 0;
        foreach (var area in _areas)
            _farthest = Mathf.Max(_farthest, area.center.magnitude + area.size.magnitude);

        for (var i = 0; i < _wisps.Length; i++)
            _wisps[i] = CreateWisp(_areas[i / _count], i);
    }

    /// <summary>The deck sails, so the wisps come past.</summary>
    /// <param name="travelled">By the deck, in the world</param>
    /// <param name="clouds">Around the deck: 0 = nothing, 1 = nothing else to see</param>
    public void Drift(Vector3 travelled, float clouds)
    {
        _drift = -Vector3.Dot(travelled, transform.TransformDirection(_wind));
        _visible = 1 - Mathf.SmoothStep(0, 1, clouds / HiddenAt);
    }

    private void Update()
    {
        if (_visible <= 0)
            return;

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
            _looks[i] = new Vector4(wisp.Kind % 2, wisp.Kind / 2, wisp.Thickness * _visible * VisiblePart(wisp));
        }

        _properties.SetVectorArray(WispProperty, _looks);
        var parameters = new RenderParams(_material) { matProps = _properties, worldBounds = new Bounds(transform.position, Vector3.one * (2 * _farthest)) };
        Graphics.RenderMeshInstanced(parameters, _quad, 0, _places);
    }

    private Wisp CreateWisp(Bounds area, int number)
    {
        // Spread evenly along the wind, so there is never a crowd or a long wait
        var along = (number % _count + Random.value) / _count;
        var size = Random.Range(_size.x, _size.y);
        return new Wisp
        {
            Area = area,
            Start = area.min + Vector3.Scale(area.size, new Vector3(Random.value, Random.value, Random.value)),
            Along = along,
            Way = WayThrough(area),
            Speed = Random.Range(_speed.x, _speed.y),
            Size = new Vector3(size, size * Random.Range(.8f, 1.1f), 1),
            Thickness = Random.Range(_thickness.x, _thickness.y),
            Kind = number % Kinds
        };
    }

    /// <summary>How far it is from one side of the area to the other, with the wind.</summary>
    private float WayThrough(Bounds area) => Mathf.Abs(_wind.x) * area.size.x + Mathf.Abs(_wind.z) * area.size.z;

    private float Travelled(Wisp wisp) => Mathf.Repeat(wisp.Along * wisp.Way + wisp.Speed * Time.time + _drift, wisp.Way);

    private Vector3 PlaceOf(Wisp wisp)
    {
        // Every wisp keeps its own distance to the side of the wind, and goes from one end of the area to the other
        var aside = Vector3.ProjectOnPlane(wisp.Start - wisp.Area.center, _wind);
        var place = wisp.Area.center + aside + _wind * (Travelled(wisp) - wisp.Way / 2);
        place.y += BobHeight * Mathf.Sin(Time.time * BobSpeed + wisp.Start.x);
        return place;
    }

    /// <summary>They come up where the wind comes from, and dissolve at the other side.</summary>
    private float VisiblePart(Wisp wisp)
    {
        var travelled = Travelled(wisp);
        return Mathf.Clamp01(Mathf.Min(travelled, wisp.Way - travelled) / _fadeDistance);
    }

    private struct Wisp
    {
        public Bounds Area;
        public Vector3 Start;
        /// <summary>Where it starts on its way: 0 is where the wind comes from, 1 is the other side.</summary>
        public float Along;
        /// <summary>In metres.</summary>
        public float Way;
        public Vector3 Position;
        public float Speed;
        public Vector3 Size;
        public float Thickness;
        public int Kind;
    }
}
