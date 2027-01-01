using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Where the land ends and the sky begins in a drawing. Of all lines above each other only the highest one counts. Places go from 0 to 1, from the
/// lower left corner of the sheet.
/// </summary>
public class Skyline
{
    private const int Columns = 360;
    private const float Nothing = -1;

    // Of the hills where nobody drew anything. In parts of the height of the sheet, and in parts of its width
    private const float LowestHill = .016f;
    private const float HighestHill = .075f;
    private const float HillsInSheet = 7;
    /// <summary>So far from a drawing the land is as low as those hills again.</summary>
    private const float Slope = .10f;

    private readonly float[] _heights = new float[Columns];
    private readonly float _horizon;
    private int _drawn;

    /// <param name="horizon">How high the eyes of the player are on the sheet</param>
    public Skyline(float horizon)
    {
        _horizon = horizon;
        Clear();
    }

    /// <summary>How much of the width of the sheet has a line.</summary>
    public float Width => _drawn / (float)Columns;

    public void Clear()
    {
        _drawn = 0;
        for (var i = 0; i < Columns; i++)
            _heights[i] = Nothing;
    }

    public void Draw(Vector2 from, Vector2 to)
    {
        if (from.x > to.x)
            (from, to) = (to, from);

        var (first, last) = (ColumnAt(from.x), ColumnAt(to.x));
        for (var column = first; column <= last; column++)
        {
            var height = first == last ? Mathf.Max(from.y, to.y) : Mathf.Lerp(from.y, to.y, (column - first) / (float)(last - first));
            if (_heights[column] < 0)
                _drawn++;
            _heights[column] = Mathf.Max(_heights[column], height);
        }
    }

    /// <summary>Below the horizon when there is nothing.</summary>
    public float HeightAt(float x)
    {
        var place = Mathf.Clamp(x * Columns - .5f, 0, Columns - 1);
        var column = Mathf.Min((int)place, Columns - 2);
        return Mathf.Lerp(_heights[column], _heights[column + 1], place - column);
    }

    /// <summary>
    /// Low hills everywhere that is still empty. They begin where a drawing ends. Returns those pieces, and each of them starts at a drawing.
    /// </summary>
    public List<(float From, float To)> Complete()
    {
        var pieces = new List<(float, float)>();
        for (var column = 0; column < Columns; column++)
        {
            if (_heights[column] >= 0)
                continue;

            var (left, right) = (column - 1, column);
            while (right < Columns && _heights[right] < 0)
                right++;
            Fill(left, right);
            pieces.Add(left < 0 ? (PlaceOf(right), 0) : (PlaceOf(left), right < Columns ? PlaceOf(right) : 1));
            column = right;
        }

        _drawn = Columns;
        return pieces;
    }

    /// <summary>What is empty between two columns with a line. Outside the sheet there is none.</summary>
    private void Fill(int left, int right)
    {
        for (var column = left + 1; column < right; column++)
        {
            var hill = Mathf.PerlinNoise(PlaceOf(column) * HillsInSheet, .5f);
            var height = _horizon + Mathf.Lerp(LowestHill, HighestHill, hill * hill);
            var away = Mathf.Min(left < 0 ? Columns : column - left, right < Columns ? right - column : Columns) / (float)Columns;
            if (away < Slope)
            {
                var passed = left < 0 ? 1 : right < Columns ? Mathf.SmoothStep(0, 1, (column - left) / (float)(right - left)) : 0;
                var line = Mathf.Lerp(_heights[Mathf.Max(left, 0)], _heights[Mathf.Min(right, Columns - 1)], passed);
                height = Mathf.Lerp(line, height, Mathf.SmoothStep(0, 1, away / Slope));
            }

            _heights[column] = height;
        }
    }

    private static int ColumnAt(float x) => Mathf.Clamp((int)(x * Columns), 0, Columns - 1);

    private static float PlaceOf(int column) => (column + .5f) / Columns;
}
