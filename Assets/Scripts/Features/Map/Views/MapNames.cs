using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// The names on a map. A name can only get its place when its font is known, one frame after it is on the paper. Then every
/// name goes to the side of its place where it covers the least.
/// </summary>
public class MapNames
{
    private const float Height = 10;
    private const float Margin = 1.6f;
    // Between a name and the edge of the map
    private const float Border = .5f;
    /// <summary>The first names don't know yet where the last ones go, so they all look again.</summary>
    private const int Rounds = 4;

    // What is worse than what. A name that covers a square millimetre of another name counts as 1
    private const float MarkPenalty = 3;
    private const float MovePenalty = 1.5f;
    private const float ShiftPenalty = .2f;

    // Above and below its place a name can go to the side, as a part of its width
    private static readonly float[] Shifts = { 0, -.2f, .2f, -.42f, .42f };

    private readonly VisualElement _layer;
    private readonly List<Rect> _marks = new();
    private readonly List<(Label Label, Vector2 Place, Vector2[] Offsets)> _names = new();

    public MapNames(VisualElement layer)
    {
        _layer = layer;
    }

    /// <summary>Something that a name should not cover.</summary>
    public void KeepFree(Vector2 middle, float radius) => _marks.Add(new Rect(middle - Vector2.one * radius, Vector2.one * (2 * radius)));

    /// <param name="offsets">
    /// Where the name can go, the best one first. Above and below: from the place to the middle of the name. To the sides:
    /// from the place to the nearest end of the name.
    /// </param>
    public void Add(string name, string style, Vector2 place, params Vector2[] offsets)
    {
        var label = new Label(name);
        label.AddToClassList("map__name");
        label.AddToClassList(style);
        _layer.Add(label);
        _names.Add((label, place, offsets));
    }

    public void Settle()
    {
        if (_names.Count == 0)
            return;

        var paper = _layer.contentRect;
        var options = _names.Select(name => Options(name.Label, name.Place, name.Offsets, paper).ToArray()).ToArray();
        // Who goes first takes the best spot, and that can leave no room for the last one. So every name goes first once
        var places = Enumerable.Range(0, options.Length)
            .Select(first => Arrange(options, first))
            .OrderBy(arrangement => arrangement.Penalty)
            .First()
            .Places;
        for (var i = 0; i < places.Length; i++)
            _names[i].Label.PutAt(places[i]);
    }

    private static (Rect[] Places, float Penalty) Arrange((Rect Area, float Penalty)[][] options, int first)
    {
        var places = new Rect[options.Length];
        var penalties = new float[options.Length];
        for (var turn = 0; turn < Rounds * places.Length; turn++)
        {
            var i = (first + turn) % places.Length;
            // Until it has a place, it is not in the way of the others
            places[i] = default;
            (places[i], penalties[i]) = options[i]
                .OrderBy(option => option.Penalty + places.Sum(other => Overlap(option.Area, other)))
                .First();
        }

        var covered = places.Select((place, i) => places.Take(i).Sum(other => Overlap(place, other))).Sum();
        return (places, penalties.Sum() + covered);
    }

    private IEnumerable<(Rect Area, float Penalty)> Options(Label label, Vector2 place, Vector2[] offsets, Rect paper)
    {
        var width = label.MeasureTextSize(label.text, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x;
        var size = new Vector2(width + Margin, Height);
        foreach (var offset in offsets)
        {
            if (offset.x != 0)
            {
                yield return Fit(place + offset + Vector2.right * (Mathf.Sign(offset.x) * size.x / 2), 0, size, paper);
                continue;
            }

            foreach (var shift in Shifts)
                yield return Fit(place + offset, shift * size.x, size, paper);
        }
    }

    /// <summary>A name at the edge moves until it is on the map.</summary>
    private (Rect Area, float Penalty) Fit(Vector2 middle, float shift, Vector2 size, Rect paper)
    {
        var wanted = middle + Vector2.right * shift - size / 2;
        var corner = new Vector2(
            Mathf.Clamp(wanted.x, Border, paper.width - size.x - Border),
            Mathf.Clamp(wanted.y, Border, paper.height - size.y - Border));
        var area = new Rect(corner, size);
        var penalty = _marks.Sum(mark => Overlap(area, mark)) * MarkPenalty
            + Vector2.Distance(corner, wanted) * MovePenalty
            + Mathf.Abs(shift) * ShiftPenalty;
        return (area, penalty);
    }

    private static float Overlap(Rect a, Rect b)
    {
        var width = Mathf.Min(a.xMax, b.xMax) - Mathf.Max(a.xMin, b.xMin);
        var height = Mathf.Min(a.yMax, b.yMax) - Mathf.Max(a.yMin, b.yMin);
        return Mathf.Max(0, width) * Mathf.Max(0, height);
    }
}
