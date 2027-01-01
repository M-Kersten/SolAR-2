using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>What the pen has drawn, before it becomes a mesh. What the numbers mean is in the shaders of the sketches.</summary>
public class SketchMesh
{
    private readonly List<Vector3> _places = new();
    private readonly List<Vector3> _directions = new();
    private readonly List<Color32> _colors = new();
    private readonly List<Vector4> _shapes = new();
    private readonly List<Vector4> _times = new();
    private readonly List<Vector4> _dashes = new();
    private readonly List<int> _corners = new();

    public int Count => _places.Count;

    public void Add(Vector3 place, Vector3 direction, Color color, Vector4 shape, Vector4 times, Vector4 dashes)
    {
        _places.Add(place);
        _directions.Add(direction);
        _colors.Add(color);
        _shapes.Add(shape);
        _times.Add(times);
        _dashes.Add(dashes);
    }

    public void Triangle(int a, int b, int c)
    {
        _corners.Add(a);
        _corners.Add(b);
        _corners.Add(c);
    }

    public void Square(int a, int b, int c, int d)
    {
        Triangle(a, b, c);
        Triangle(a, c, d);
    }

    /// <param name="haste">For every step: what is left of the time that it takes</param>
    public void Hurry(float[] haste)
    {
        for (var i = 0; i < _times.Count; i++)
        {
            var times = _times[i];
            var part = haste[Mathf.RoundToInt(times.z)];
            _times[i] = new Vector4(times.x * part, times.y * part, times.z, times.w);
        }
    }

    /// <summary>One after the other, so a later layer is always drawn over an earlier one.</summary>
    public static Mesh Join(string name, SketchMesh[] layers)
    {
        var mesh = new Mesh { name = name, indexFormat = layers.Sum(layer => layer.Count) > ushort.MaxValue ? IndexFormat.UInt32 : IndexFormat.UInt16 };
        mesh.SetVertices(layers.SelectMany(layer => layer._places).ToList());
        mesh.SetNormals(layers.SelectMany(layer => layer._directions).ToList());
        mesh.SetColors(layers.SelectMany(layer => layer._colors).ToList());
        mesh.SetUVs(0, layers.SelectMany(layer => layer._shapes).ToList());
        mesh.SetUVs(1, layers.SelectMany(layer => layer._times).ToList());
        mesh.SetUVs(2, layers.SelectMany(layer => layer._dashes).ToList());
        var corners = new List<int>();
        var first = 0;
        foreach (var layer in layers)
        {
            corners.AddRange(layer._corners.Select(corner => corner + first));
            first += layer.Count;
        }

        mesh.SetTriangles(corners, 0);
        // The shader makes the lines a bit wider than the mesh
        var bounds = mesh.bounds;
        bounds.Expand(.05f);
        mesh.bounds = bounds;
        return mesh;
    }
}
