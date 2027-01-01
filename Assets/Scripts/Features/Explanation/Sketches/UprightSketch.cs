using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>How there can be ice on Mercury, so close to the Sun, and how people found it.</summary>
public class UprightSketch : SketchView
{
    private const float EarthTilt = 23;
    private const float Globe = .145f;
    private static readonly Vector3 EarthMiddle = new(-.27f, -.02f);
    private static readonly Vector3 Mercury = new(.27f, -.02f);

    // The crater, cut in two
    private const float Rim = .27f;
    private const float RimHeight = -.02f;
    private const float Floor = -.25f;
    private const float FloorWidth = .15f;
    private static readonly Quaternion Lying = Quaternion.Euler(74, 0, 0);

    private static readonly Vector3 Radar = new(-.43f, .2f);

    private Transform _earth;
    private Transform _mercury;
    private Transform _messenger;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // One leans, and one doesn't
        pen.On(0, 0);
        var leaning = SketchPen.OnCircle(EarthTilt);
        pen.Line(EarthMiddle - leaning * (Globe * 1.42f), EarthMiddle - leaning * (Globe * 1.01f));
        pen.Line(EarthMiddle + leaning * (Globe * 1.01f), EarthMiddle + leaning * (Globe * 1.55f));
        pen.Line(Mercury + Vector3.down * (Globe * 1.42f), Mercury + Vector3.down * (Globe * 1.01f));
        pen.Line(Mercury + Vector3.up * (Globe * 1.01f), Mercury + Vector3.up * (Globe * 1.55f));
        pen.Width = SketchPen.Thin;
        pen.Dashes(.022f);
        pen.Line(EarthMiddle + Vector3.up * (Globe * 1.03f), EarthMiddle + Vector3.up * (Globe * 1.62f));
        pen.Solid();
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Normal;
        pen.Circle(EarthMiddle, Globe * 1.45f, null, 1, EarthTilt - 2);
        pen.Width = SketchPen.Thick;
        pen.Write("23°", EarthMiddle + At(.035f, Globe * 1.78f), .1f);
        pen.Write("<1°", Mercury + At(.015f, Globe * 1.78f), .1f);
        yield return null;

        // The crater at the pole
        pen.On(1);
        pen.Width = SketchPen.Thick;
        pen.Curve(At(-.54f, RimHeight - .085f), At(-.42f, RimHeight - .06f), At(-Rim - .05f, RimHeight - .01f), At(-Rim, RimHeight), At(-Rim + .05f, RimHeight - .09f),
            At(-FloorWidth, Floor + .012f), At(0, Floor - .008f), At(FloorWidth, Floor + .012f), At(Rim - .05f, RimHeight - .09f), At(Rim, RimHeight), At(Rim + .05f, RimHeight - .01f),
            At(.42f, RimHeight - .06f), At(.54f, RimHeight - .085f));
        pen.Width = SketchPen.Thin;
        pen.Circle(At(0, RimHeight), Rim, Lying, -89, 89);
        pen.Ink = SketchShapes.Faintly(SketchPen.Cream);
        pen.Circle(At(0, (RimHeight + Floor) / 2), Rim * .72f, Lying, -88, 88);
        yield return null;
        pen.On(1, 1);
        // Only half of it is above the edge of the world
        pen.Sun(At(-.49f, RimHeight - .07f, .02f), .055f, 7, -78, 82);
        pen.Dashes(.075f, .4f);
        pen.Line(At(-.42f, RimHeight - .015f), At(-Rim, RimHeight + .012f), At(Rim - .012f, RimHeight + .034f));
        pen.Line(At(-.43f, RimHeight + .02f), At(.5f, RimHeight + .085f));
        pen.Solid();
        pen.Ink = SketchShapes.Faintly(SketchPen.Cream);
        pen.Width = SketchPen.Thin;
        for (var i = 0; i < 13; i++)
        {
            // Dark, as somebody draws that with a pencil
            var x = -.2f + .033f * i;
            pen.Line(At(x - .03f, Mathf.Max(Wall(x - .03f) + .012f, Floor + .012f)), At(x + .035f, RimHeight - .03f));
        }
        yield return null;

        // Radar
        pen.On(2, 2);
        pen.Dish(Radar, Quaternion.LookRotation(At(.43f, -.38f, -.3f)), .085f, SketchPen.Shade);
        pen.Dashes(.06f, .6f);
        pen.Line(Radar + At(.07f, -.07f), At(-.06f, Floor + .03f));
        pen.Ink = SketchPen.Coral;
        pen.Width = .012f;
        foreach (var shift in new[] { 0f, .05f })
            pen.Line(At(-.02f + shift, Floor + .03f), Radar + At(.12f + shift, -.035f + shift * .8f));
        pen.Solid();
        pen.Width = SketchPen.Normal;
        foreach (var radius in new[] { .05f, .085f, .12f })
            pen.Circle(At(0, Floor + .01f), radius, null, -48, 62);
        yield return null;

        // It could be ice
        pen.On(3, 3);
        pen.Ink = SketchPen.Ice;
        DrawCrystal(pen, At(-.07f, Floor - .002f, -.02f), .15f, -16);
        DrawCrystal(pen, At(.01f, Floor - .006f, -.05f), .2f, 3);
        DrawCrystal(pen, At(.085f, Floor + .002f, -.01f), .13f, 20);
        pen.Ink = SketchPen.Coral;
        pen.Width = .011f;
        pen.Write("?", At(.01f, .05f), .25f);
        yield return null;

        // And it is
        pen.On(4);
        pen.Ink = SketchPen.Coral;
        pen.Width = .011f;
        pen.Write("H₂", At(-.05f, Floor + .03f, -.05f), .13f);
        pen.Ink = SketchPen.Ice;
        pen.Write("O", At(.085f, Floor + .03f, -.05f), .13f);
        pen.Ink = SketchPen.Coral;
        pen.Width = .016f;
        pen.Dots(.07f, .17f);
        foreach (var x in new[] { -.1f, -.03f, .04f, .11f })
            pen.Line(At(x, -.07f, -.04f), At(x * 1.3f, .2f, -.04f));
        yield return null;

        _earth = pen.In("Earth", EarthMiddle);
        yield return null;
        pen.On(0, 0);
        pen.Earth(Vector3.zero, Globe, Quaternion.identity);
        yield return null;
        _mercury = pen.In("Mercury", Mercury);
        yield return null;
        pen.On(0, 0);
        pen.Ball(Vector3.zero, Globe * .997f, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        foreach (var (latitude, longitude, size) in new[] { (20, -30, .034f), (-25, 10, .045f), (40, 35, .022f), (-5, 50, .024f), (5, 100, .04f), (-35, 130, .03f), (30, 150, .036f), (-15, 190, .045f), (35, 220, .025f), (-40, -60, .026f), (0, -80, .03f), (62, 0, .024f) })
            pen.Spot(Vector3.zero, Globe, latitude, longitude, size);
        yield return null;

        _messenger = pen.In("Messenger");
        yield return null;
        pen.On(4);
        pen.Frame(Vector3.zero, .05f, .045f);
        foreach (var side in new[] { -1, 1 })
        {
            pen.Line(At(side * .025f, 0), At(side * .05f, 0));
            pen.Frame(At(side * .085f, 0), .07f, .034f);
            pen.Line(At(side * .085f, .017f), At(side * .085f, -.017f));
        }

        // Its umbrella against the Sun
        pen.Width = SketchPen.Thick;
        pen.Curve(At(-.045f, .03f, -.02f), At(-.02f, .048f, -.03f), At(.02f, .048f, -.03f), At(.045f, .03f, -.02f));
    }

    protected override void Move(int step, float inStep, float time)
    {
        _earth.localRotation = Quaternion.Euler(0, 0, -EarthTilt) * Quaternion.Euler(0, -time * 26, 0);
        _mercury.localRotation = Quaternion.Euler(0, -time * 13, 0);
        _messenger.localPosition = At(.36f * Mathf.Sin(inStep * .8f - 1.2f), .27f + .012f * Mathf.Sin(time * 1.9f), -.04f);
        _messenger.localRotation = Quaternion.Euler(0, 0, -7 * Mathf.Cos(inStep * .8f - 1.2f));
    }

    /// <summary>How high the ground is, in the crater.</summary>
    private static float Wall(float x)
    {
        var away = Mathf.Abs(x);
        return away < FloorWidth ? Floor : Mathf.Lerp(Floor, RimHeight, (away - FloorWidth) / (Rim - FloorWidth));
    }

    private static void DrawCrystal(SketchPen pen, Vector3 foot, float height, float lean)
    {
        var turn = Quaternion.Euler(0, 0, -lean);
        var half = height * .17f;
        Vector3 Place(float x, float y) => foot + turn * new Vector3(x * half, y * height);
        pen.Patch(new Color(SketchPen.Ice.r, SketchPen.Ice.g, SketchPen.Ice.b, .35f), Place(-1, 0), Place(-1, .74f), Place(.1f, 1), Place(1, .7f), Place(1, 0));
        pen.Line(Place(-1, 0), Place(-1, .74f), Place(.1f, 1), Place(1, .7f), Place(1, 0));
        pen.Line(Place(-1, .74f), Place(-.1f, .64f), Place(1, .7f));
        pen.Line(Place(-.1f, .64f), Place(-.1f, 0));
    }
}
