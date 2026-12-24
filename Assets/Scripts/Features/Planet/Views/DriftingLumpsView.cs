using UnityEngine;

/// <summary>
/// Loose lumps that drift past the player from left to right and slowly turn. They are drawn together without objects of
/// their own, so many of them cost little.
/// </summary>
public class DriftingLumpsView : MonoBehaviour
{
    private const float BobHeight = .05f;
    private const float BobSpeed = .2f;
    private const float TurnSpeed = 14;

    [SerializeField]
    private Mesh[] _shapes;

    [SerializeField, Tooltip("Needs GPU instancing")]
    private Material _material;

    [SerializeField, Tooltip("Lumps of each shape")]
    private int _count = 14;

    [SerializeField, Tooltip("Where they drift, from the middle of the floor. They come in on the left and leave on the right")]
    private Bounds _area = new(new Vector3(0, .9f, 6.9f), new Vector3(26, 2.4f, 9));

    [SerializeField, Tooltip("Smallest and largest radius in metres. Small ones are more common")]
    private Vector2 _size = new(.02f, .18f);

    [SerializeField, Tooltip("Slowest and fastest, in metres per second")]
    private Vector2 _speed = new(.05f, .15f);

    private Lump[][] _lumps;
    private Matrix4x4[] _places;

    private void Awake()
    {
        _places = new Matrix4x4[_count];
        _lumps = new Lump[_shapes.Length][];
        for (var shape = 0; shape < _shapes.Length; shape++)
        {
            _lumps[shape] = new Lump[_count];
            for (var i = 0; i < _count; i++)
                _lumps[shape][i] = CreateLump();
        }
    }

    private void Update()
    {
        var parameters = new RenderParams(_material) { worldBounds = new Bounds(transform.position, _area.size * 2) };
        for (var shape = 0; shape < _shapes.Length; shape++)
        {
            for (var i = 0; i < _count; i++)
                _places[i] = transform.localToWorldMatrix * PlaceOf(_lumps[shape][i]);

            Graphics.RenderMeshInstanced(parameters, _shapes[shape], 0, _places);
        }
    }

    private Lump CreateLump()
    {
        var nearby = Random.value;
        // The nearest lumps are the smallest, or they would fill the view
        var size = Mathf.Lerp(_size.x, _size.y, Mathf.Pow(Random.value, 2.4f)) * Mathf.Lerp(.35f, 1, nearby * 6);
        return new Lump
        {
            Start = _area.min + Vector3.Scale(_area.size, new Vector3(Random.value, Random.value, nearby)),
            Speed = Random.Range(_speed.x, _speed.y),
            Size = Vector3.Scale(new Vector3(size, size, size), new Vector3(1, Random.Range(.7f, 1), Random.Range(.8f, 1.15f))),
            Rotation = Random.rotation,
            Axis = Random.onUnitSphere,
            Spin = Random.Range(-1f, 1f) * TurnSpeed
        };
    }

    private Matrix4x4 PlaceOf(Lump lump)
    {
        var place = lump.Start;
        place.x = _area.min.x + Mathf.Repeat(place.x - _area.min.x + lump.Speed * Time.time, _area.size.x);
        place.y += BobHeight * Mathf.Sin(Time.time * BobSpeed + lump.Start.x);
        return Matrix4x4.TRS(place, Quaternion.AngleAxis(lump.Spin * Time.time, lump.Axis) * lump.Rotation, lump.Size);
    }

    private struct Lump
    {
        public Vector3 Start;
        public float Speed;
        public Vector3 Size;
        public Quaternion Rotation;
        public Vector3 Axis;
        /// <summary>In degrees per second.</summary>
        public float Spin;
    }
}
