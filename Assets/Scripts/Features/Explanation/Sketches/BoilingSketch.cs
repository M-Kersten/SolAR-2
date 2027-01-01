using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>Why water boils and freezes at the same time where the air is thin.</summary>
public class BoilingSketch : SketchView
{
    // The player looks into the mug
    private static readonly Quaternion Leaning = Quaternion.Euler(-20, 0, 0);
    private static readonly Vector3 Mug = new(-.12f, -.24f);
    private const float Radius = .125f;
    private const float Height = .23f;
    private const float Water = Height - .035f;

    private static readonly Vector3 Glass = new(.29f, -.2f);
    private const float GlassHeight = .46f;
    private static readonly Vector3 Pump = new(.37f, -.27f);

    private Transform _lid;
    private Transform _air;
    private Transform _handle;

    protected override IEnumerator Draw(SketchPen pen)
    {
        pen.On(0);
        DrawMug(pen);
        yield return null;

        // No lid, and nearly no air
        pen.On(1, 1);
        pen.Width = SketchPen.Thin;
        pen.Arrow(InMug(0, Height + .2f), InMug(0, Height + .1f), .022f);
        foreach (var (first, last) in new[] { (1, 2), (4, 4) })
        {
            pen.On(first, last);
            pen.Ink = SketchPen.Ice;
            pen.Width = .015f;
            for (var i = 0; i < 6; i++)
            {
                pen.Dots(.062f + .007f * (i % 3), .1f + .02f * (i % 2));
                // On the outside, or the player doesn't see them
                var x = -.085f + .034f * i;
                var z = -Mathf.Sqrt(Radius * Radius - x * x) * 1.06f;
                pen.Line(InMug(x, .03f, z), InMug(x, Water - .01f, z));
                pen.Line(InMug(x, Water + .01f, z * .4f), InMug(x * 1.15f, Height + .05f, z * .4f));
            }
        }
        yield return null;

        pen.On(1, 3);
        pen.Thermometer(Glass, GlassHeight, 0, SketchPen.Coral);
        yield return null;
        pen.On(1, 2);
        pen.Fill(Glass, GlassHeight * .55f, SketchPen.Coral);
        pen.Width = SketchPen.Thick;
        pen.Write("2°", Glass + At(.155f, GlassHeight * .5f), .13f);
        yield return null;

        // The fast ones fly away
        pen.On(2, 2);
        pen.Ink = SketchPen.Coral;
        pen.Width = .019f;
        pen.Dots(.13f, .5f);
        for (var i = 0; i < 7; i++)
        {
            var side = (i - 3) / 3f;
            pen.Curve(InMug(side * .085f, Water, -.03f), InMug(side * .12f, Height + .12f, -.05f), Mug + At(side * .26f, .47f + .06f * (1 - side * side), -.08f));
        }
        yield return null;

        // What is left is cold
        pen.On(3, 3);
        pen.Fill(Glass, GlassHeight * .16f, SketchPen.Ice);
        pen.Ink = SketchPen.Ice;
        pen.Width = SketchPen.Thick;
        pen.Arrow(Glass + At(.1f, GlassHeight * .72f), Glass + At(.1f, GlassHeight * .3f), .05f);
        pen.Width = SketchPen.Normal;
        pen.Line(Enumerable.Range(0, 10).Select(i => InMug(-.108f + .024f * i, Water + (i % 2 == 0 ? .004f : .03f), -.03f)).ToArray());
        DrawFlake(pen, InMug(.01f, Height + .16f), .062f);
        DrawFlake(pen, InMug(-.15f, Height + .09f), .038f);
        DrawFlake(pen, InMug(.145f, Height + .08f), .034f);
        yield return null;

        // In a lab
        pen.On(4);
        pen.Curve(Mug + At(-.24f, -.01f), Mug + At(-.24f, .17f), Mug + At(-.235f, .3f), Mug + At(-.19f, .42f), Mug + At(-.1f, .485f), Mug + At(0, .5f),
            Mug + At(.1f, .485f), Mug + At(.19f, .42f), Mug + At(.235f, .3f), Mug + At(.24f, .17f), Mug + At(.24f, -.01f));
        pen.Ball(Mug + At(0, .522f), .02f, SketchPen.Shade);
        pen.Circle(Mug + At(0, -.01f), .285f, Leaning * Quaternion.Euler(90, 0, 0));
        pen.Width = SketchPen.Thin;
        pen.Curve(Mug + At(-.2f, .16f), Mug + At(-.195f, .29f), Mug + At(-.155f, .38f));
        pen.Width = SketchPen.Normal;
        pen.Turned(Pump, Leaning, new[] { new Vector2(.055f, .2f), new Vector2(.055f, 0), new Vector2(0, 0) }, SketchPen.Shade, 30, .055f);
        pen.Circle(Pump + Leaning * At(0, .2f), .055f, Leaning * Quaternion.Euler(90, 0, 0));
        pen.Circle(Pump, .055f, Leaning * Quaternion.Euler(90, 0, 0), 90, 270);
        pen.Curve(Mug + At(.235f, .01f), Mug + At(.32f, -.03f), Mug + At(.36f, .03f), Pump + At(-.055f, .03f));
        pen.Width = .013f;
        pen.Dots(.05f, .16f);
        pen.Curve(Mug + At(.1f, .1f), Mug + At(.19f, .06f), Mug + At(.235f, .01f, -.01f), Mug + At(.32f, -.03f, -.01f), Mug + At(.36f, .03f, -.01f), Pump + At(-.055f, .03f, -.01f));
        pen.Line(Pump + At(.06f, .05f), Pump + At(.2f, .12f));
        yield return null;

        _lid = pen.In("Lid");
        yield return null;
        pen.On(0, 0);
        pen.At(.9f);
        pen.Turned(InMug(0, Height + .004f), Leaning, new[] { new Vector2(0, .03f), new Vector2(Radius * 1.1f, .03f), new Vector2(Radius * 1.1f, 0) }, SketchPen.Shade, 40, Radius * 1.1f);
        pen.Circle(InMug(0, Height + .034f), Radius * 1.1f, Leaning * Quaternion.Euler(90, 0, 0));
        pen.Circle(InMug(0, Height + .004f), Radius * 1.1f, Leaning * Quaternion.Euler(90, 0, 0), 90, 270);
        yield return null;
        _air = pen.In("Air");
        yield return null;
        pen.On(0, 0);
        pen.At(1.5f);
        pen.Width = .012f;
        for (var i = -2; i <= 2; i++)
            pen.Arrow(Mug + At(i * .062f, .58f - .012f * i * i, -.02f), InMug(i * .05f, Height + .075f, i % 2 == 0 ? -.05f : .03f), .05f);
        yield return null;

        _handle = pen.In("Handle");
        yield return null;
        pen.On(4);
        pen.At(1.4f);
        pen.Line(Vector3.zero, At(0, .13f));
        pen.Width = .012f;
        pen.Line(At(-.055f, .13f), At(.055f, .13f));
    }

    protected override void Move(int step, float inStep, float time)
    {
        // The air pushes, and the lid stays where it is
        _air.localPosition = Vector3.down * (.016f * (.5f + .5f * Mathf.Sin(time * 4.2f)));
        _lid.localPosition = Vector3.down * (.003f * (.5f + .5f * Mathf.Sin(time * 4.2f)));
        _handle.localPosition = Pump + Leaning * (Vector3.up * (.15f + .05f * Mathf.Cos(Mathf.Max(0, inStep - 1.8f) * 5)));
    }

    private static Vector3 InMug(float x, float y, float z = 0) => Mug + Leaning * new Vector3(x, y, z);

    private static void DrawMug(SketchPen pen)
    {
        var lying = Leaning * Quaternion.Euler(90, 0, 0);
        pen.Turned(Mug, Leaning, new[] { new Vector2(Radius, Height), new Vector2(Radius, .02f), new Vector2(Radius * .93f, 0), new Vector2(0, 0) }, SketchPen.Shade, 44, Radius);
        pen.Circle(InMug(0, Height), Radius, lying);
        pen.Circle(InMug(0, .006f), Radius * .97f, lying, 88, 272);
        foreach (var size in new[] { 1f, .62f })
            pen.Curve(InMug(Radius, Height * (.52f + .32f * size)), InMug(Radius + .078f * size, Height * (.52f + .27f * size)),
                InMug(Radius + .08f * size, Height * (.52f - .2f * size)), InMug(Radius, Height * (.52f - .3f * size)));
        pen.Ink = SketchPen.Ice;
        pen.Circle(InMug(0, Water), Radius * .95f, lying);
        pen.Width = SketchPen.Thin;
        pen.Curve(InMug(-.06f, Water, .02f), InMug(-.03f, Water, .035f), InMug(0, Water, .02f), InMug(.03f, Water, .035f));
    }

    private static void DrawFlake(SketchPen pen, Vector3 middle, float radius)
    {
        for (var arm = 0; arm < 6; arm++)
        {
            var outward = SketchPen.OnCircle(60 * arm);
            pen.Line(middle, middle + outward * radius);
            pen.Line(middle + SketchPen.OnCircle(60 * arm - 16) * radius * .88f, middle + outward * radius * .58f, middle + SketchPen.OnCircle(60 * arm + 16) * radius * .88f);
        }
    }
}
