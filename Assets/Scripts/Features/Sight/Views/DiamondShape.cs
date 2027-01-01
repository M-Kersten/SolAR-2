using UnityEngine;

/// <summary>
/// A diamond as it grows by itself: two pyramids on top of each other, with the tips and some of the edges cut off. It has a radius of about 1.
/// The mesh, the shader and the light that falls through it all use these same flat sides.
/// </summary>
public static class DiamondShape
{
    /// <summary>The same as in Diamond.shader.</summary>
    public const int FacetCount = 18;
    private const int Sides = 8;
    private const int Tips = 6;

    /// <summary>How much light a diamond bends.</summary>
    public const float Index = 2.42f;
    /// <summary>How much light it mirrors when you look straight at it.</summary>
    private const float StraightMirror = .172f;

    // How uneven it grew
    private const float Unevenness = .10f;
    private const int Seed = 5;

    /// <summary>The direction in which every flat side looks, and how far it is from the middle (W).</summary>
    public static readonly Vector4[] Facets = Grow();

    private static Vector4[] Grow()
    {
        var facets = new Vector4[FacetCount];
        for (var i = 0; i < FacetCount; i++)
        {
            Vector3 way;
            float away;
            if (i < Sides)
                (way, away) = (new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1), Mathf.Lerp(.50f, .57f, Chance(i, 0)));
            else if (i < Sides + Tips)
            {
                way = Vector3.zero;
                way[(i - Sides) / 2] = (i & 1) * 2 - 1;
                away = Mathf.Lerp(.74f, .88f, Chance(i, 0));
            }
            else
            {
                var around = (i + Chance(i, 1)) * Mathf.PI / 2;
                way = new Vector3(Mathf.Cos(around), Mathf.Lerp(-.5f, .5f, Chance(i, 2)), Mathf.Sin(around));
                away = Mathf.Lerp(.60f, .66f, Chance(i, 0));
            }

            way = way.normalized + (new Vector3(Chance(i, 3), Chance(i, 4), Chance(i, 5)) - Vector3.one / 2) * Unevenness;
            facets[i] = way.normalized;
            facets[i].w = away;
        }

        return facets;
    }

    /// <summary>From 0 to 1, always the same for the same numbers.</summary>
    private static float Chance(int facet, int number)
    {
        var value = Mathf.Sin((facet + Seed) * 127.1f + number * 311.7f) * 43758.5453f;
        return value - Mathf.Floor(value);
    }

    /// <summary>Where a ray from outside meets the diamond.</summary>
    public static bool Enter(Vector3 from, Vector3 way, out Vector3 place, out Vector3 side)
    {
        var (first, last) = (0f, float.PositiveInfinity);
        side = Vector3.zero;
        foreach (var facet in Facets)
        {
            var speed = Vector3.Dot(facet, way);
            var away = facet.w - Vector3.Dot(facet, from);
            if (speed < 0 && away / speed > first)
                (first, side) = (away / speed, facet);
            else if (speed > 0)
                last = Mathf.Min(last, away / speed);
        }

        place = from + way * first;
        return first > 0 && first < last;
    }

    /// <summary>Where a ray from inside meets the next flat side.</summary>
    public static Vector3 Next(ref Vector3 place, Vector3 way)
    {
        var (nearest, side) = (float.PositiveInfinity, Vector3.up);
        foreach (var facet in Facets)
        {
            var speed = Vector3.Dot(facet, way);
            if (speed < .0001f)
                continue;

            var away = (facet.w - Vector3.Dot(facet, place)) / speed;
            if (away < nearest)
                (nearest, side) = (away, facet);
        }

        place += way * Mathf.Max(0, nearest);
        return side;
    }

    /// <param name="side">On the side where the ray comes from</param>
    /// <param name="bending">How much more it bends light there than here</param>
    /// <returns>False when the light can't get through, and bounces back</returns>
    public static bool Bend(Vector3 way, Vector3 side, float bending, out Vector3 bent)
    {
        var straight = -Vector3.Dot(way, side);
        var left = 1 - (1 - straight * straight) / (bending * bending);
        bent = left < 0 ? Vector3.zero : way / bending + side * (straight / bending - Mathf.Sqrt(left));
        return left >= 0;
    }

    /// <param name="straight">0 for light that only skims it, 1 for light from straight ahead, on the side of the air</param>
    public static float Mirror(float straight) => StraightMirror + (1 - StraightMirror) * Mathf.Pow(1 - Mathf.Clamp01(straight), 5);
}
