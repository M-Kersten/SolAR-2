using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Draws with light in the night sky: points and lines, as wide for the player wherever they are. Everybody who wants something in
/// the sky asks for it again in every frame, before this makes one mesh of all of it.
/// </summary>
[DefaultExecutionOrder(200)]
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class StarPenView : MonoBehaviour
{
    // The mesh is all around the player, so it is never out of sight
    private const float Everywhere = 1000;

    /// <summary>Of the two triangles in a square.</summary>
    private static readonly int[] Corners = { 0, 1, 2, 0, 2, 3 };

    private readonly List<Vector3> _places = new();
    private readonly List<Vector4> _shapes = new();
    private readonly List<Vector3> _lights = new();
    private readonly List<int> _corners = new();
    private PlayerRig _playerRig;
    private MeshRenderer _renderer;
    private Mesh _mesh;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _renderer = GetComponent<MeshRenderer>();
        _mesh = new Mesh { name = "Starlight" };
        _mesh.MarkDynamic();
        GetComponent<MeshFilter>().sharedMesh = _mesh;
    }

    private void OnDestroy() => Destroy(_mesh);

    /// <param name="place">In the world</param>
    /// <param name="size">In degrees, with its glow</param>
    /// <param name="light">1 is as bright as a bright star</param>
    public void Dot(Vector3 place, float size, Color light)
    {
        var sight = place - Eyes;
        var right = Vector3.Cross(Vector3.up, sight).normalized;
        var up = Vector3.Cross(sight, right).normalized;
        var radius = RadiusOf(size, sight.magnitude);
        Square(place - right * radius, place + right * radius, up * radius, up * radius, light, 0, 0);
    }

    /// <param name="width">In degrees</param>
    public void Line(Vector3 from, Vector3 to, float width, Color light)
    {
        var (first, last) = (from - Eyes, to - Eyes);
        var aside = Vector3.Cross(to - from, first).normalized;
        Square(from, to, aside * RadiusOf(width, first.magnitude), aside * RadiusOf(width, last.magnitude), light, 1, Vector3.Angle(first, last));
    }

    private Vector3 Eyes => _playerRig.Camera.transform.position;

    private static float RadiusOf(float size, float distance) => distance * Mathf.Tan(size / 2 * Mathf.Deg2Rad);

    /// <param name="kind">0 for a point and 1 for a line: that is how the shader knows them apart</param>
    private void Square(Vector3 from, Vector3 to, Vector3 fromSide, Vector3 toSide, Color light, float kind, float length)
    {
        var first = _places.Count;
        _places.Add(from - fromSide);
        _places.Add(from + fromSide);
        _places.Add(to + toSide);
        _places.Add(to - toSide);
        // For a point this is the place on the square, for a line only X counts
        _shapes.Add(new Vector4(-1, -1, kind, 0));
        _shapes.Add(new Vector4(kind > 0 ? 1 : -1, kind > 0 ? -1 : 1, kind, 0));
        _shapes.Add(new Vector4(1, 1, kind, length));
        _shapes.Add(new Vector4(kind > 0 ? -1 : 1, kind > 0 ? 1 : -1, kind, length));
        for (var i = 0; i < 4; i++)
            _lights.Add(new Vector3(light.r, light.g, light.b));
        foreach (var corner in Corners)
            _corners.Add(first + corner);
    }

    /// <summary>After everybody has drawn.</summary>
    private void LateUpdate()
    {
        _mesh.Clear();
        _renderer.enabled = _places.Count > 0;
        if (_places.Count > 0)
        {
            _mesh.SetVertices(_places);
            _mesh.SetUVs(0, _shapes);
            _mesh.SetUVs(1, _lights);
            _mesh.SetTriangles(_corners, 0, false);
            _mesh.bounds = new Bounds(Vector3.zero, Vector3.one * Everywhere);
        }

        _places.Clear();
        _shapes.Clear();
        _lights.Clear();
        _corners.Clear();
    }
}
