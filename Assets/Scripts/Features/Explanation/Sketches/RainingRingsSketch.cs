using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>How the rings of Saturn rain down, and how long there is still something left of them.</summary>
public class RainingRingsSketch : SketchView
{
    private const float Globe = .15f;
    private static readonly Vector3 Saturn = new(-.06f, .01f);
    private static readonly Quaternion Turn = Quaternion.Euler(-22, 0, -12);
    private static readonly float[] Rings = { .2f, .218f, .236f, .262f, .28f, .298f, .316f };
    /// <summary>In degrees: where the ice comes down.</summary>
    private const float RainLatitude = 43;

    private static readonly Vector3 Head = new(.27f, -.2f);
    private static readonly Vector3 Balloon = new(.27f, .17f);

    private Transform _dust;
    private Transform _balloon;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // As long ago as it takes from now
        pen.On(0, 0);
        pen.Width = SketchPen.Thick;
        pen.Arrow(At(0, -.16f), At(-.53f, -.16f), .05f);
        pen.Arrow(At(0, -.16f), At(.53f, -.16f), .05f);
        pen.Ink = SketchPen.Coral;
        pen.Line(At(0, -.21f), At(0, -.11f));
        pen.Ink = SketchPen.Cream;
        pen.Width = SketchPen.Normal;
        pen.Person(At(0, -.085f), .16f);
        DrawDinosaur(pen, At(-.33f, -.12f), 1.5f);
        pen.Ball(At(.35f, .05f), .1f, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        foreach (var latitude in new[] { -35, -8, 22, 48 })
            pen.Parallel(At(.35f, .05f), .101f, Turn, latitude);
        pen.Ink = SketchShapes.Faintly(SketchPen.Cream);
        pen.Dashes(.022f);
        pen.Circle(At(.35f, .05f), .17f, Turn * Quaternion.Euler(90, 0, 0));
        pen.Circle(At(.35f, .05f), .2f, Turn * Quaternion.Euler(90, 0, 0));
        yield return null;

        // The Sun and a balloon do the same
        pen.On(1, 1);
        pen.Sun(At(-.47f, .28f), .055f);
        pen.Dashes(.06f, .4f);
        foreach (var (x, y) in new[] { (-.3f, .1f), (-.34f, -.02f), (-.22f, .18f) })
            pen.Line(At(-.47f, .28f) + (At(x, y) - At(-.47f, .28f)).normalized * .12f, At(x, y));
        pen.Solid();
        pen.Circle(Head, .09f);
        pen.Width = SketchPen.Thin;
        foreach (var side in new[] { -1, 1 })
            pen.Curve(Head + At(side * .043f, .012f), Head + At(side * .034f, .024f), Head + At(side * .024f, .012f));
        pen.Curve(Head + At(-.035f, -.03f), Head + At(0, -.05f), Head + At(.035f, -.03f));
        for (var i = -4; i <= 4; i++)
        {
            var root = Head + SketchPen.OnCircle(i * 15) * .09f;
            pen.Curve(root, root + At(i * .006f, .06f), root + At(i * .003f, .115f - .006f * i * i));
        }
        yield return null;

        // Down along the magnetic field
        pen.On(2, 4);
        pen.Ball(Saturn, Globe, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        pen.Ink = SketchShapes.Faintly(SketchPen.Cream);
        foreach (var latitude in new[] { -62, -20, 12, 62 })
            pen.Parallel(Saturn, Globe * 1.005f, Turn, latitude);
        foreach (var (last, leavesAt, from, count) in new[] { (4, 1.2f, 0, 3), (4, 2.4f, 3, 2), (4, 3.6f, 5, 2) })
        {
            // In the last step they go one after the other
            pen.On(2, last, leavesAt);
            foreach (var radius in Rings.Skip(from).Take(count))
                pen.Circle(Saturn, radius, Turn * Quaternion.Euler(90, 0, 0));
        }

        foreach (var (first, last) in new[] { (2, 2), (4, 4) })
        {
            pen.On(first, last);
            pen.Ink = SketchPen.Ice;
            foreach (var longitude in new[] { -75f, -25, 25, 75, 130, 230 })
            foreach (var side in new[] { -1, 1 })
            {
                pen.Width = SketchPen.Thin;
                pen.Solid();
                if (first == 2)
                    pen.Path(part => OnField(longitude, side, part), 26);
                pen.Width = .013f;
                pen.Dots(.055f, .14f);
                pen.Path(part => OnField(longitude, side, part), 26);
            }
        }
        yield return null;

        // Two bands glow, and somebody on a mountain sees that
        pen.On(3, 3);
        pen.Ink = SketchPen.Coral;
        pen.Width = .016f;
        foreach (var latitude in new[] { -RainLatitude, RainLatitude })
            pen.Parallel(Saturn, Globe * 1.01f, Turn, latitude);
        yield return null;
        pen.On(3, 3);
        pen.Curve(At(.22f, -.36f), At(.31f, -.31f), At(.38f, -.235f), At(.44f, -.235f), At(.5f, -.3f), At(.56f, -.34f));
        pen.Curve(At(.375f, -.235f), At(.375f, -.19f), At(.395f, -.155f), At(.425f, -.155f), At(.447f, -.19f), At(.447f, -.235f));
        pen.Line(At(.378f, -.19f), At(.447f, -.19f));
        pen.Width = .012f;
        pen.Line(At(.4f, -.165f), At(.385f, -.145f));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thin;
        pen.Dashes(.04f, -.25f);
        pen.Line(At(.375f, -.135f, -.02f), Saturn + At(.11f, .09f, -.12f));
        pen.Line(At(.375f, -.135f, -.02f), Saturn + At(.1f, -.1f, -.12f));
        yield return null;

        // Less and less
        pen.On(4);
        pen.At(.4f);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Write("300", At(.4f, .06f), .11f);
        pen.At(2.6f);
        pen.Line(At(.28f, .09f), At(.52f, .14f));
        pen.Write("100", At(.4f, -.11f), .11f);
        yield return null;

        _dust = pen.In("Dust");
        yield return null;
        pen.On(1, 1);
        for (var i = 0; i < 5; i++)
        {
            var place = At(-.34f + .085f * i, -.02f + .11f * ((i * 3) % 5 - 1.4f) * .55f, .03f * (i % 2));
            pen.Ball(place, .019f, SketchPen.Shade);
            pen.Ink = SketchPen.Coral;
            pen.Width = SketchPen.Normal;
            pen.Line(place + At(.026f, .034f), place + At(.05f, .034f));
            if (i % 2 == 0)
                pen.Line(place + At(.038f, .022f), place + At(.038f, .046f));
            pen.Ink = SketchPen.Cream;
        }
        yield return null;

        _balloon = pen.In("Balloon", Balloon);
        yield return null;
        pen.On(1, 1);
        pen.Loop(At(0, .105f), At(.075f, .065f), At(.085f, -.005f), At(.045f, -.075f), At(0, -.1f), At(-.045f, -.075f), At(-.085f, -.005f), At(-.075f, .065f));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thin;
        pen.Curve(At(-.045f, .03f), At(-.03f, .065f), At(0, .078f));
        pen.Ink = SketchPen.Cream;
        pen.Line(At(0, -.1f), At(-.012f, -.116f), At(.012f, -.116f), At(0, -.1f));
        pen.Back();
    }

    protected override void Move(int step, float inStep, float time)
    {
        _dust.localPosition = At(.012f * Mathf.Sin(time * .9f), .014f * Mathf.Sin(time * 1.3f));
        _balloon.localPosition = Balloon + At(.03f * Mathf.Sin(time * 1.1f), .006f * Mathf.Sin(time * 2.1f));
        _balloon.localRotation = Quaternion.Euler(0, 0, -5 * Mathf.Sin(time * 1.1f));
    }

    /// <summary>Along the magnetic field, from the rings to the planet.</summary>
    /// <param name="side">1 for the north, and -1 for the south</param>
    private static Vector3 OnField(float longitude, int side, float part)
    {
        // As around every magnet: the closer to the pole, the closer to the middle
        var outermost = Globe * 1.02f / Mathf.Pow(Mathf.Cos(RainLatitude * Mathf.Deg2Rad), 2);
        var latitude = RainLatitude * part;
        var away = outermost * Mathf.Pow(Mathf.Cos(latitude * Mathf.Deg2Rad), 2);
        return Saturn + Turn * (SketchShapes.OnBall(latitude * side, longitude) * away);
    }

    private static void DrawDinosaur(SketchPen pen, Vector3 foot, float size)
    {
        pen.Width = SketchPen.Normal;
        pen.Curve(new[]
        {
            (-.15f, .025f), (-.095f, .062f), (-.045f, .105f), (.005f, .1f), (.03f, .125f), (.047f, .178f), (.072f, .2f), (.098f, .192f), (.092f, .178f), (.07f, .172f),
            (.062f, .12f), (.055f, .07f), (.047f, .045f), (.045f, .002f), (.026f, .002f), (.024f, .038f), (-.02f, .04f), (-.03f, .002f), (-.05f, .002f), (-.053f, .045f), (-.09f, .04f), (-.15f, .025f)
        }.Select(point => foot + At(point.Item1, point.Item2) * size).ToArray());
        pen.Ball(foot + At(.08f, .189f, -.006f) * size, .0045f * size, SketchPen.Cream, false);
    }
}
