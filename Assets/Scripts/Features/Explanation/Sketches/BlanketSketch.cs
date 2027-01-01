using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>Why it is so hot on Venus: its air lets the sunlight in, and keeps the heat.</summary>
public class BlanketSketch : SketchView
{
    private const float Layer = .08f;
    private static readonly Vector3 Cold = new(-.34f, -.25f);
    private static readonly Vector3 Hot = new(.12f, -.25f);
    private static readonly Vector3 EarthMiddle = new(-.13f, 0);
    private static readonly Vector3 Venus = new(-.33f, .14f);
    private static readonly Vector3 Telescope = new(.33f, -.17f);

    private Transform[] _molecules;
    private Transform _clouds;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // The gas above the ground
        pen.On(0, 1);
        pen.Width = SketchPen.Thick;
        pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), Ground(Mathf.Lerp(-.54f, .54f, part))), 48);
        yield return null;
        pen.On(0, 0);
        pen.Width = SketchPen.Thick;
        pen.Write("96% CO₂", At(0, .22f), .13f);
        yield return null;

        // Light comes in, heat stays in
        pen.On(1, 1);
        pen.Sun(At(-.44f, .3f), .05f);
        pen.Dashes(.07f, .35f);
        foreach (var x in new[] { -.4f, -.27f, -.14f })
        {
            pen.Line(At(x + .03f, .24f), At(x + .17f, Ground(x + .17f) + .02f));
            pen.Head(At(x + .17f, Ground(x + .17f) + .015f), At(.14f, -.47f), .034f);
        }

        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Dashes(.06f, .22f);
        foreach (var x in new[] { -.02f, .17f, .35f })
        {
            pen.Curve(At(x, Ground(x) + .02f), At(x + .03f, -.08f), At(x + .055f, .015f), At(x + .09f, .035f), At(x + .125f, .015f), At(x + .15f, -.08f), At(x + .17f, Ground(x + .17f) + .02f));
            pen.Head(At(x + .172f, Ground(x + .17f) + .016f), At(.02f, -.2f), .04f);
        }
        yield return null;

        // Without, and with
        pen.On(2, 2);
        // Everything in this sky is orange, so the warm figures are not
        foreach (var (foot, level, color, text, x) in new[] { (Cold, .2f, SketchPen.Ice, "−40°", .24f), (Hot, .97f, SketchPen.Coral, "464°", .26f) })
        {
            pen.Ink = SketchPen.Cream;
            pen.Width = SketchPen.Normal;
            pen.Thermometer(foot, .5f, level, color);
            pen.Width = SketchPen.Thick;
            pen.Write(text, foot + At(x, .17f), .125f);
        }
        yield return null;

        // The Earth has a thin one
        pen.On(3, 3);
        pen.Earth(EarthMiddle, .2f, Quaternion.Euler(-14, 0, -18), 15);
        pen.Ink = SketchPen.Coral;
        pen.Dashes(.03f, .03f);
        pen.Circle(EarthMiddle, .236f);
        pen.Solid();
        pen.Ink = SketchPen.Cream;
        pen.Width = SketchPen.Thick;
        pen.Write("+33°", At(.32f, -.055f), .13f);
        yield return null;

        // Somebody heard the heat
        pen.On(4);
        pen.Ball(Venus, .15f, SketchPen.Shade);
        pen.Path(part => At(Mathf.Lerp(.02f, .54f, part), -.325f + .006f * Mathf.Sin(part * 15)), 24);
        pen.Dish(Telescope, Quaternion.LookRotation(Venus - Telescope + Vector3.back * .25f), .13f, SketchPen.Shade);
        pen.Line(Telescope + At(-.015f, -.02f), Telescope + At(-.055f, -.155f), Telescope + At(.06f, -.155f), Telescope + At(.02f, -.02f));
        pen.Write("1956", At(-.28f, -.3f), .11f);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        foreach (var shift in new[] { -.035f, .035f })
        {
            pen.Dashes(.13f, .2f);
            pen.Wave(At(-.19f, .1f + shift, -.1f), At(.22f, -.1f + shift, -.1f), .014f, 8);
        }
        yield return null;

        _molecules = new[] { At(-.41f, Layer + .01f), At(-.13f, Layer + .05f), At(.12f, Layer), At(.38f, Layer + .045f), At(-.22f, Layer - .125f, .12f), At(.25f, Layer - .095f, .12f) }.Select((place, i) =>
        {
            var molecule = pen.In("Molecule", place);
            pen.On(0, 1);
            pen.Width = SketchPen.Thin;
            foreach (var side in new[] { -1, 1 })
            {
                foreach (var y in new[] { -.007f, .007f })
                    pen.Line(At(side * .02f, y), At(side * .048f, y));
                pen.Ball(At(side * .066f, 0), .024f, SketchPen.Coral * .8f);
            }

            pen.Ball(Vector3.zero, .02f, SketchPen.Shade);
            return molecule;
        }).ToArray();
        yield return null;

        _clouds = pen.In("Clouds", Venus);
        yield return null;
        pen.On(4);
        pen.Width = SketchPen.Thin;
        foreach (var latitude in new[] { -48f, -20, 8, 34, 58 })
            pen.Path(part => SketchShapes.OnBall(latitude + 4 * Mathf.Sin(part * 6 * Mathf.PI + latitude), 365 * part) * .153f, 70);
    }

    protected override void Move(int step, float inStep, float time)
    {
        for (var i = 0; i < _molecules.Length; i++)
        {
            // It trembles while the heat is in it
            var heat = step == 1 ? 9 : 3;
            _molecules[i].localRotation = Quaternion.Euler(0, 20 * Mathf.Sin(time * .7f + i), (i * 47 % 60 - 30) + heat * Mathf.Sin(time * (step == 1 ? 9 : 1.1f) + i * 2));
        }

        _clouds.localRotation = Quaternion.Euler(-14, 0, 12) * Quaternion.Euler(0, time * 16, 0);
    }

    private static float Ground(float x) => -.26f - .12f * x * x;
}
