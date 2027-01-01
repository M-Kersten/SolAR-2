using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>What a round stone tells about the river that it lay in.</summary>
public class PebbleSketch : SketchView
{
    private const float Radius = .118f;
    private static readonly Vector3 Stone = new(-.21f, -.06f);
    private static readonly Vector3 GolfBall = new(.21f, -.06f);

    // Of the angular stone that it was: where its corners were, in degrees, and how far from its middle
    private static readonly (float Angle, float Distance)[] Corners = { (12, 1.44f), (72, 1.38f), (128, 1.5f), (186, 1.4f), (248, 1.46f), (308, 1.4f) };
    private const float Worn = .17f;

    private const float SmallRadius = .046f;
    private const float RollDuration = 4.4f;

    private static readonly Vector3 Drum = new(-.27f, 0);
    private static readonly Quaternion DrumTurn = Quaternion.Euler(0, 24, 0);
    private const float DrumRadius = .17f;
    private const float DrumDepth = .2f;

    private Transform _drum;
    private Transform _stone;
    private Transform _leaf;
    private Transform[] _tumbling;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // As large as a golf ball, and the wind blows past it
        pen.On(0, 0);
        pen.Path(part => At(Mathf.Lerp(-.53f, .53f, part), -.182f + .008f * Mathf.Sin(part * 17)), 40);
        pen.Ball(Stone, Radius, SketchPen.Shade);
        DrawMarks(pen, Stone, Radius);
        pen.Ball(GolfBall, Radius, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        foreach (var (latitude, count) in new[] { (-52, 3), (-26, 5), (0, 5), (26, 5), (52, 3) })
        for (var i = 0; i < count; i++)
        {
            var longitude = (i - (count - 1) / 2f) * 30 / Mathf.Cos(latitude * Mathf.Deg2Rad) * .9f;
            pen.Spot(GolfBall, Radius, latitude, longitude, .0135f);
        }

        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        foreach (var y in new[] { -.085f, -.045f })
            pen.Line(At(-.035f, y), At(.035f, y));
        yield return null;
        pen.On(0, 0);
        pen.Width = SketchPen.Thin;
        pen.Dashes(.15f, .5f);
        foreach (var (y, end) in new[] { (.13f, .36f), (.2f, .5f), (.27f, .25f) })
            pen.Curve(At(-.54f, y - .02f), At(-.25f, y + .012f), At(0, y - .005f), At(end - .1f, y), At(end, y + .028f), At(end - .012f, y + .075f), At(end - .055f, y + .066f), At(end - .05f, y + .03f));
        yield return null;

        // In that river
        pen.On(1, 1);
        var foot = At(-.02f, -.35f);
        const float height = .68f;
        pen.Person(foot, height);
        pen.Width = SketchPen.Thin;
        pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), -.358f + .006f * Mathf.Sin(part * 23)), 40);
        pen.Ink = SketchPen.Ice;
        foreach (var (level, z) in new[] { (.07f, -.07f), (.07f, .09f), (.47f, -.07f), (.47f, .09f) })
        {
            pen.Width = z < 0 ? SketchPen.Thick : SketchPen.Thin;
            pen.Dashes(.2f, .22f);
            var (y, shift) = (foot.y + level * height, z * 30);
            pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), y + .009f * Mathf.Sin(part * 30 + shift), z), 60);
        }
        yield return null;

        // Its corners are gone
        pen.On(2, 2);
        pen.Ball(Vector3.zero, Worn, SketchPen.Shade);
        DrawMarks(pen, Vector3.zero, Worn);
        pen.Ink = SketchPen.Coral;
        pen.Line(Corners.Append(Corners[0]).Select(corner => OfCorner(corner, 1)).ToArray());
        pen.Width = SketchPen.Thin;
        foreach (var corner in Corners)
            for (var line = 0; line < 3; line++)
            {
                var middle = OfCorner(corner, 1 - .1f * (line + 1));
                var along = Vector3.Cross(middle, Vector3.forward).normalized * (Worn * .11f * (line + 1));
                pen.Line(middle - along, middle + along);
            }
        yield return null;

        // Rolling for 50 kilometres
        pen.On(3, 3);
        pen.Width = SketchPen.Normal;
        pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), Bed(Mathf.Lerp(-.54f, .54f, part))), 60);
        pen.Width = SketchPen.Thin;
        // On its way it gets rounder
        foreach (var (x, roundness) in new[] { (-.44f, 0f), (0, .65f), (.44f, 1) })
        {
            var corners = Corners.Select(corner => At(x, Bed(x) + SmallRadius * 1.25f, .05f) + SketchPen.OnCircle(corner.Angle) * (Mathf.Lerp(corner.Distance, 1, roundness) * SmallRadius)).ToArray();
            if (roundness > 0)
                pen.Loop(corners);
            else
                pen.Line(corners.Append(corners[0]).ToArray());
        }

        pen.Ink = SketchPen.Ice;
        pen.Dashes(.17f, .3f);
        foreach (var above in new[] { .15f, .19f })
            pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), Bed(Mathf.Lerp(-.54f, .54f, part)) + above, .05f), 60);
        yield return null;
        pen.On(3, 3);
        pen.Arrow(At(0, -.24f), At(-.48f, -.24f), .04f);
        pen.Arrow(At(0, -.24f), At(.48f, -.24f), .04f);
        pen.Width = SketchPen.Thick;
        pen.Write("50 km", At(0, -.375f), .105f);
        yield return null;

        // A drum and a real river
        pen.On(4);
        pen.Turned(Drum, DrumTurn * Quaternion.Euler(90, 0, 0), new[] { new Vector2(DrumRadius, DrumDepth / 2), new Vector2(DrumRadius, -DrumDepth / 2) }, SketchPen.Shade, 48);
        foreach (var z in new[] { DrumDepth / 2, -DrumDepth / 2 })
            pen.Circle(Drum + DrumTurn * At(0, 0, z), DrumRadius, DrumTurn);
        foreach (var angle in new[] { 0, 180 })
            pen.Line(Drum + DrumTurn * (SketchPen.OnCircle(angle) * DrumRadius + Vector3.back * (DrumDepth / 2)), Drum + DrumTurn * (SketchPen.OnCircle(angle) * DrumRadius + Vector3.forward * (DrumDepth / 2)));
        pen.Ink = SketchPen.Coral;
        pen.Circle(Drum, DrumRadius * 1.3f, DrumTurn, -50, 45);
        pen.Head(Drum + DrumTurn * (SketchPen.OnCircle(46) * (DrumRadius * 1.3f)), DrumTurn * SketchPen.OnCircle(136), .045f);
        pen.Ink = SketchPen.Cream;
        pen.Curve(At(.17f, .24f, .2f), At(.25f, .14f, .12f), At(.15f, .02f, 0), At(.22f, -.12f, -.1f), At(.08f, -.27f, -.2f));
        pen.Curve(At(.25f, .24f, .2f), At(.36f, .14f, .12f), At(.29f, .02f, 0), At(.45f, -.12f, -.1f), At(.4f, -.27f, -.2f));
        pen.Ink = SketchPen.Ice;
        pen.Width = SketchPen.Thin;
        pen.Dashes(.12f, .2f);
        pen.Curve(At(.2f, .23f, .2f), At(.295f, .14f, .12f), At(.205f, .02f, 0), At(.3f, -.12f, -.1f), At(.2f, -.27f, -.2f));
        pen.Curve(At(.225f, .23f, .2f), At(.325f, .14f, .12f), At(.245f, .02f, 0), At(.375f, -.12f, -.1f), At(.3f, -.27f, -.2f));
        yield return null;

        _drum = pen.In("Drum", Drum);
        yield return null;
        pen.On(4);
        pen.At(.5f);
        pen.Width = SketchPen.Thin;
        for (var rib = 0; rib < 8; rib++)
            pen.Line(SketchPen.OnCircle(45 * rib) * DrumRadius + Vector3.back * (DrumDepth / 2), SketchPen.OnCircle(45 * rib) * DrumRadius + Vector3.forward * (DrumDepth / 2));
        yield return null;

        _stone = pen.In("Stone");
        yield return null;
        pen.On(3);
        pen.At(.3f);
        pen.Ball(Vector3.zero, SmallRadius, SketchPen.Shade);
        DrawMarks(pen, Vector3.zero, SmallRadius);
        yield return null;
        _leaf = pen.In("Leaf");
        yield return null;
        pen.On(1, 1);
        pen.Ink = SketchPen.Coral;
        pen.Loop(At(-.04f, 0), At(0, .017f), At(.045f, .004f), At(0, -.012f));
        pen.Line(At(-.04f, 0), At(-.065f, .012f));
        yield return null;
        _tumbling = Enumerable.Range(0, 3).Select(i =>
        {
            var stone = pen.In("Tumbling");
            pen.On(4);
            pen.Ball(Vector3.zero, .03f - .004f * i, SketchPen.Shade);
            DrawMarks(pen, Vector3.zero, .03f - .004f * i);
            return stone;
        }).ToArray();
    }

    protected override void Move(int step, float inStep, float time)
    {
        var drifted = Mathf.Repeat(inStep / 5.2f + .12f, 1);
        _leaf.localPosition = At(Mathf.Lerp(-.52f, .52f, drifted), -.018f + .009f * Mathf.Sin(time * 2), -.1f);
        _leaf.localRotation = Quaternion.Euler(0, 0, 7 * Mathf.Sin(time * 1.7f));

        if (step == 3)
        {
            // Every time a bit further, and it starts again
            var x = Mathf.Lerp(-.49f, .49f, Mathf.Repeat(Mathf.Max(0, inStep - .7f) / RollDuration, 1));
            _stone.localPosition = At(x, Bed(x) + SmallRadius, -.02f);
            _stone.localRotation = Quaternion.Euler(0, 0, -x / SmallRadius * Mathf.Rad2Deg);
            _stone.localScale = Vector3.one;
        }
        else
            _stone.localScale = Vector3.zero;

        _drum.localRotation = DrumTurn * Quaternion.Euler(0, 0, -time * 78);
        for (var i = 0; i < _tumbling.Length; i++)
        {
            // The wall takes it up, and there it falls back
            var turn = Mathf.Repeat(time * .55f + i * .36f, 1);
            var angle = turn < .7f ? Mathf.Lerp(205, 105, turn / .7f) : Mathf.Lerp(105, 205, (turn - .7f) / .3f);
            var away = DrumRadius - .034f - (turn < .7f ? 0 : .05f * Mathf.Sin((turn - .7f) / .3f * Mathf.PI));
            _tumbling[i].localPosition = Drum + DrumTurn * (SketchPen.OnCircle(angle) * away + Vector3.forward * (.05f * (i - 1)));
            _tumbling[i].localRotation = Quaternion.Euler(0, 0, -time * 190 - 80 * i);
        }
    }

    private static float Bed(float x) => .03f - .13f * x + .012f * Mathf.Sin(x * 21) - .1f;

    private static Vector3 OfCorner((float Angle, float Distance) corner, float part) => SketchPen.OnCircle(corner.Angle) * (corner.Distance * part * Worn);

    /// <summary>So the player sees that it turns.</summary>
    private static void DrawMarks(SketchPen pen, Vector3 middle, float radius)
    {
        var width = pen.Width;
        pen.Width = SketchPen.Thin;
        foreach (var places in new[] { new[] { (35, -50), (20, -25), (28, 0) }, new[] { (-20, 15), (-35, 35), (-25, 58) }, new[] { (-10, -45), (-28, -30) }, new[] { (48, 30), (30, 42) } })
            pen.Curve(places.Select(place => middle + SketchShapes.OnBall(place.Item1, place.Item2) * (radius * 1.01f)).ToArray());
        pen.Width = width;
    }
}
