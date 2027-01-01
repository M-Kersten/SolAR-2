using UnityEngine;

/// <summary>A round rope along a row of points, as a mesh that can change in every frame.</summary>
public class RopeShape
{
    /// <summary>The picture of the rope shows so much of it, in metres.</summary>
    private const float PictureLength = .24f;

    private readonly int _sides;
    private readonly Vector3[] _places;
    private readonly Vector3[] _normals;
    private readonly Vector4[] _tangents;
    private readonly Vector2[] _onPicture;

    public Mesh Mesh { get; }

    public RopeShape(int points, int sides)
    {
        _sides = sides;
        // The first and the last corner of a ring are at the same place, but not on the picture
        var around = sides + 1;
        _places = new Vector3[points * around];
        _normals = new Vector3[_places.Length];
        _tangents = new Vector4[_places.Length];
        _onPicture = new Vector2[_places.Length];
        Mesh = new Mesh { name = "Rope" };
        Mesh.MarkDynamic();

        var faces = new int[(points - 1) * sides * 6];
        var next = 0;
        for (var ring = 0; ring < points - 1; ring++)
        {
            for (var side = 0; side < sides; side++)
            {
                var corner = ring * around + side;
                foreach (var other in new[] { 0, around, 1, 1, around, around + 1 })
                    faces[next++] = corner + other;
            }
        }

        Mesh.vertices = _places;
        Mesh.triangles = faces;
    }

    /// <param name="points">In the space of the object that shows the mesh</param>
    /// <param name="marks">How far along the rope each point is, in metres. The threads stay at their mark when the rope runs</param>
    public void Draw(Vector3[] points, float[] marks, float radius)
    {
        var last = points.Length - 1;
        var aside = Vector3.zero;
        for (var ring = 0; ring <= last; ring++)
        {
            var along = (points[Mathf.Min(ring + 1, last)] - points[Mathf.Max(ring - 1, 0)]).normalized;
            // Every ring turns as little as it can from the one before, or the rope would be twisted in a bend
            aside = ring == 0 ? Vector3.Cross(along, Mathf.Abs(along.y) < .9f ? Vector3.up : Vector3.right) : aside;
            aside = Vector3.ProjectOnPlane(aside, along).normalized;
            var up = Vector3.Cross(along, aside);
            for (var side = 0; side <= _sides; side++)
            {
                var corner = ring * (_sides + 1) + side;
                var part = side / (float)_sides;
                var (sine, cosine) = (Mathf.Sin(part * Mathf.PI * 2), Mathf.Cos(part * Mathf.PI * 2));
                var normal = aside * cosine + up * sine;
                Vector4 tangent = up * cosine - aside * sine;
                tangent.w = 1;
                _places[corner] = points[ring] + normal * radius;
                _normals[corner] = normal;
                _tangents[corner] = tangent;
                _onPicture[corner] = new Vector2(part, marks[ring] / PictureLength);
            }
        }

        Mesh.vertices = _places;
        Mesh.normals = _normals;
        Mesh.tangents = _tangents;
        Mesh.uv = _onPicture;
        Mesh.RecalculateBounds();
    }
}
