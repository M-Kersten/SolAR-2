using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>How a camera sees something where the Sun is far away.</summary>
public class FarLampSketch : SketchView
{
    // The light of a lamp goes away from the player, to the right
    private static readonly Vector3 Lamp = new(-.46f, .04f, -.14f);
    private static readonly Vector3 Away = Quaternion.Euler(0, 52, 0) * Vector3.forward;
    private static readonly Vector3 Aside = Quaternion.Euler(0, 52, 0) * Vector3.right;
    private const float FirstScreen = .42f;
    private const float HalfScreen = .085f;

    private static readonly Vector3 Bucket = new(-.24f, -.27f);
    private static readonly Quaternion Leaning = Quaternion.Euler(-20, 0, 0);
    private const float BucketHeight = .27f;
    private const float BucketTop = .14f;
    private const float BucketFoot = .1f;
    private const float FillingStart = .8f;
    private const float FillingDuration = 4;

    private static readonly Vector3 EarthMiddle = new(-.43f, -.17f);
    private static readonly Vector3 VoyagerPlace = new(.37f, .15f);

    private Transform _water;
    private Transform _hand;
    private Transform _voyager;
    private Transform[] _program;
    private Transform _turningCamera;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // Twice as far, four times as dark
        pen.On(0, 0);
        pen.Ball(Lamp, .04f, SketchPen.Coral);
        pen.Sun(Lamp, .042f, 7, 120, 420);
        foreach (var (distance, count, strength) in new[] { (FirstScreen, 1, .62f), (2 * FirstScreen, 2, .17f) })
        for (var column = 0; column < count; column++)
        for (var row = 0; row < count; row++)
        {
            var middle = Lamp + Away * distance + (Aside * (column - (count - 1) / 2f) + Vector3.up * (row - (count - 1) / 2f)) * (2 * HalfScreen);
            var corners = new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) }.Select(corner => middle + (Aside * corner.Item1 + Vector3.up * corner.Item2) * HalfScreen).ToArray();
            pen.Patch(new Color(SketchPen.Cream.r, SketchPen.Cream.g, SketchPen.Cream.b, strength), corners);
            pen.Line(corners.Append(corners[0]).ToArray());
        }

        pen.Width = SketchPen.Thin;
        foreach (var (x, y) in new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) })
            pen.Line(Lamp + (Away * FirstScreen + (Aside * x + Vector3.up * y) * HalfScreen) * .16f, Lamp + Away * (2 * FirstScreen) + (Aside * x + Vector3.up * y) * (2 * HalfScreen));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Write("1", Lamp + Away * FirstScreen + Vector3.down * .24f, .11f);
        pen.Write("4", Lamp + Away * (2 * FirstScreen) + Vector3.down * .33f, .13f);
        yield return null;

        // Nineteen times as far
        pen.On(1, 1);
        pen.Sun(At(-.49f, .2f), .03f, 8);
        pen.Width = SketchPen.Thin;
        pen.Line(At(-.42f, .2f), At(.43f, .2f));
        for (var i = 1; i <= 19; i++)
            pen.Line(At(-.45f + .0465f * i, .18f), At(-.45f + .0465f * i, .22f));
        pen.Width = SketchPen.Normal;
        pen.Ball(At(-.4035f, .2f, -.01f), .013f, SketchPen.Ice, false);
        pen.Ball(At(.49f, .2f), .05f, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        pen.Circle(At(.49f, .2f), .078f, Quaternion.Euler(0, 70, 0) * Quaternion.Euler(0, 0, 8));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Write("19×", At(0, .255f), .11f);
        pen.Ink = SketchPen.Cream;
        pen.Width = SketchPen.Normal;
        pen.Path(part => At(Mathf.Lerp(-.46f, .46f, part), -.24f + .012f * Mathf.Sin(part * 11)), 44);
        pen.Sun(At(.06f, -.235f), .085f, 7, -86, 86);
        pen.Width = SketchPen.Thin;
        foreach (var (x, y, size) in new[] { (-.2f, .02f, .03f), (-.27f, -.02f, .022f), (.27f, .01f, .026f) })
            pen.Curve(At(x - size, y + size * .35f), At(x - size * .4f, y + size * .5f), At(x, y), At(x + size * .4f, y + size * .5f), At(x + size, y + size * .35f));
        foreach (var (x, height) in new[] { (-.34f, .13f), (-.28f, .1f) })
        {
            pen.Line(At(x, -.235f), At(x, -.235f + height * .5f));
            pen.Loop(At(x, -.235f + height), At(x + height * .22f, -.235f + height * .62f), At(x, -.235f + height * .42f), At(x - height * .22f, -.235f + height * .62f));
        }
        yield return null;

        // A bucket in the rain
        pen.On(2, 2);
        pen.Turned(Bucket, Leaning, new[] { new Vector2(BucketTop, BucketHeight), new Vector2(BucketFoot, 0), new Vector2(0, 0) }, SketchPen.Shade, 40, BucketTop);
        pen.Circle(Bucket + Leaning * At(0, BucketHeight), BucketTop, Leaning * Quaternion.Euler(90, 0, 0));
        pen.Circle(Bucket, BucketFoot, Leaning * Quaternion.Euler(90, 0, 0), 88, 272);
        pen.Ink = SketchPen.Ice;
        for (var i = 0; i < 9; i++)
        {
            pen.Width = SketchPen.Normal;
            pen.Dashes(.085f + .013f * (i % 3), .55f + .07f * (i % 2));
            var x = Bucket.x - .2f + .05f * i;
            var isInside = Mathf.Abs(x - Bucket.x) < BucketTop - .02f;
            pen.Line(At(x + .03f, .37f - .02f * (i % 2), .02f), At(x, isInside ? Bucket.y + BucketHeight * .96f : Bucket.y + .02f * (i % 3), .02f));
        }
        yield return null;

        // And a camera that looks for 15 seconds
        pen.On(2, 2);
        var camera = At(.27f, -.17f);
        pen.Frame(camera, .24f, .16f);
        pen.Line(camera + At(-.05f, .08f), camera + At(-.035f, .11f), camera + At(.035f, .11f), camera + At(.05f, .08f));
        pen.Circle(camera + Vector3.back * .02f, .058f);
        pen.Circle(camera + Vector3.back * .04f, .036f);
        pen.Width = SketchPen.Normal;
        pen.Circle(At(.27f, .14f), .085f);
        pen.Line(At(.255f, .227f), At(.255f, .247f), At(.285f, .247f), At(.285f, .227f));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Write("15 s", At(.27f, .275f), .085f);
        yield return null;

        // With and without turning along
        pen.On(3, 3);
        foreach (var x in new[] { -.28f, .28f })
        {
            pen.Width = SketchPen.Normal;
            pen.Frame(At(x, .1f), .44f, .36f);
            pen.Width = SketchPen.Thin;
        }

        pen.Width = .05f;
        pen.Ink = SketchShapes.Faintly(SketchPen.Cream);
        pen.At(1);
        pen.Line(At(-.41f, .03f), At(-.15f, .17f));
        pen.Ink = SketchPen.Cream;
        pen.Ball(At(.28f, .1f), .055f, SketchPen.Cream * .75f);
        pen.Width = SketchPen.Thin;
        foreach (var (latitude, longitude, size) in new[] { (20, -20, .012f), (-25, 15, .016f), (-10, -45, .009f), (38, 25, .01f) })
            pen.Spot(At(.28f, .1f), .055f, latitude, longitude, size);

        pen.Dots(.11f);
        foreach (var y in new[] { .225f, -.02f })
            pen.Line(At(.12f, y), At(.45f, y - .01f));
        pen.Solid();
        pen.Width = SketchPen.Normal;
        DrawCamera(pen, At(-.28f, -.23f));
        yield return null;

        // Software for somebody who has left already
        pen.On(4);
        pen.Earth(EarthMiddle, .105f, Quaternion.Euler(-10, 0, -15), 10);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thin;
        pen.Dashes(.045f, .3f);
        pen.Path(part => OnWay(part), 50);
        yield return null;

        _water = pen.In("Water");
        yield return null;
        pen.On(2, 2);
        pen.At(.8f);
        pen.Ink = SketchPen.Ice;
        pen.Width = SketchPen.Thick;
        pen.Circle(Vector3.zero, BucketFoot, Leaning * Quaternion.Euler(90, 0, 0), 90, 270);
        yield return null;
        _hand = pen.In("Hand", At(.27f, .14f, -.005f));
        yield return null;
        pen.On(2, 2);
        pen.Ink = SketchPen.Coral;
        pen.Line(Vector3.zero, At(0, .068f));
        yield return null;
        _turningCamera = pen.In("Camera", At(.28f, -.23f));
        yield return null;
        pen.On(3, 3);
        DrawCamera(pen, Vector3.zero);
        pen.Ink = SketchPen.Coral;
        pen.Circle(Vector3.zero, .135f, null, -38, 30);
        pen.Head(SketchPen.OnCircle(32) * .135f, SketchPen.OnCircle(122), .034f);
        yield return null;

        _voyager = pen.In("Voyager", VoyagerPlace);
        yield return null;
        pen.On(4);
        pen.Dish(Vector3.zero, Quaternion.LookRotation(EarthMiddle - VoyagerPlace + Vector3.back * .5f), .085f, SketchPen.Shade);
        pen.Turned(At(.035f, .02f, .03f), Quaternion.Euler(-20, 20, 0), new[] { new Vector2(0, .025f), new Vector2(.038f, .025f), new Vector2(.038f, -.025f), new Vector2(0, -.025f) }, SketchPen.Shade, 10, 0, true);
        pen.Width = SketchPen.Thin;
        pen.Line(At(.05f, .05f, .03f), At(.13f, .2f, .03f));
        pen.Line(At(.07f, .01f, .03f), At(.18f, -.02f, .03f), At(.18f, -.05f, .03f), At(.15f, -.05f, .03f), At(.15f, -.014f, .03f));
        pen.Line(At(.01f, -.03f, .05f), At(.05f, -.17f, .05f));
        yield return null;

        _program = Enumerable.Range(0, 5).Select(i =>
        {
            var number = pen.In("Number");
            pen.On(4);
            pen.Ink = SketchPen.Coral;
            pen.Width = SketchPen.Thick;
            pen.Write(i * 2 % 3 == 0 ? "1" : "0", Vector3.down * .03f, .06f);
            return number;
        }).ToArray();
        pen.Back();
    }

    protected override void Move(int step, float inStep, float time)
    {
        var filled = Mathf.Clamp01((inStep - FillingStart) / FillingDuration);
        _water.localPosition = Bucket + Leaning * (Vector3.up * (BucketHeight * Mathf.Lerp(.06f, .8f, filled)) + Vector3.back * .003f);
        _water.localScale = Vector3.one * Mathf.Lerp(BucketFoot, BucketTop, Mathf.Lerp(.06f, .8f, filled)) / BucketFoot;
        _hand.localRotation = Quaternion.Euler(0, 0, -90 * filled);
        _turningCamera.localRotation = Quaternion.Euler(0, 0, 14 * Mathf.Cos(Mathf.Max(0, inStep - 1) * 1.1f));
        _voyager.localPosition = VoyagerPlace + At(.005f * Mathf.Sin(time), .008f * Mathf.Sin(time * .8f));
        for (var i = 0; i < _program.Length; i++)
        {
            var part = inStep * .2f - i * .17f;
            part = part < 0 ? 0 : Mathf.Repeat(part, 1);
            _program[i].localPosition = OnWay(Mathf.Lerp(.1f, .93f, part)) + At(-.02f, .05f);
            _program[i].localScale = Vector3.one * Mathf.Clamp01(Mathf.Min(part, 1 - part) * 9);
        }
    }

    private static Vector3 OnWay(float part)
    {
        return Vector3.Lerp(EarthMiddle, VoyagerPlace, part) + Vector3.up * (.1f * Mathf.Sin(part * Mathf.PI)) + Vector3.back * .01f;
    }

    private static void DrawCamera(SketchPen pen, Vector3 middle)
    {
        pen.Frame(middle + Vector3.down * .01f, .13f, .085f);
        pen.Frame(middle + Vector3.up * .05f, .055f, .035f);
        pen.Circle(middle + At(0, -.01f, -.01f), .027f);
    }
}
