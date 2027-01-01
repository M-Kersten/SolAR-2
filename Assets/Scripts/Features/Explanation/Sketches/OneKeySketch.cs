using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>How people still talk with Voyager 2, now that it only hears one note.</summary>
public class OneKeySketch : SketchView
{
    private const int Keys = 31;
    private const float KeyWidth = .035f;
    private const float KeyLength = .17f;
    /// <summary>This one works.</summary>
    private const int Working = 18;
    private static readonly Vector3 Keyboard = new(0, -.2f);
    /// <summary>It lies, and the player looks down on it.</summary>
    private static readonly Quaternion Lying = Quaternion.Euler(-34, 0, 0);

    private static readonly Vector3 EarthMiddle = new(.04f, .17f);
    private const float SoundTime = .9f;
    private static readonly Vector3 DishMiddle = new(-.33f, .03f);
    private const float SlideStart = .7f;
    private const float SlideDuration = 2.6f;

    private Transform _key;
    private Transform _tone;
    private Transform _string;
    private Transform _note;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // One ear is broken, and the other one is a bit deaf
        pen.On(0, 0);
        pen.Dish(DishMiddle, Quaternion.LookRotation(new Vector3(-.5f, .4f, -.8f)), .15f, SketchPen.Shade);
        pen.Curve(DishMiddle + At(.05f, -.03f, .03f), At(-.12f, .02f), At(-.06f, .15f), At(.05f, .17f));
        pen.Curve(DishMiddle + At(.05f, -.03f, .03f), At(-.12f, -.06f), At(-.06f, -.17f), At(.05f, -.18f));
        foreach (var y in new[] { .17f, -.18f })
            pen.Frame(At(.17f, y), .24f, .2f);
        pen.Width = SketchPen.Thin;
        pen.Write("1978", At(.42f, .135f), .085f);
        pen.Width = SketchPen.Normal;
        foreach (var y in new[] { .17f, -.18f })
            DrawEar(pen, At(.17f, y), .07f);
        pen.Ink = SketchPen.Coral;
        pen.Width = .014f;
        pen.Line(At(.075f, .255f, -.01f), At(.265f, .085f, -.01f));
        pen.Line(At(.265f, .255f, -.01f), At(.075f, .085f, -.01f));
        yield return null;

        // A piano with one key
        pen.On(1);
        pen.Width = SketchPen.Thin;
        pen.Ink = new Color(SketchPen.Cream.r, SketchPen.Cream.g, SketchPen.Cream.b, .6f);
        for (var i = 0; i <= Keys; i++)
            pen.Line(OnKeyboard(i - .5f, 0), OnKeyboard(i - .5f, 1));
        foreach (var far in new[] { 0, 1 })
            pen.Line(OnKeyboard(-.5f, far), OnKeyboard(Keys - .5f, far));
        for (var i = 0; i < Keys - 1; i++)
            if (i % 7 is not (2 or 6))
            {
                pen.Width = .014f;
                pen.Line(OnKeyboard(i + .5f, .95f), OnKeyboard(i + .5f, .45f));
            }
        yield return null;

        // A tuning peg and a string
        pen.On(2, 2);
        pen.Line(At(-.44f, .2f), At(-.44f, .26f), At(-.3f, .26f), At(-.3f, .2f), At(-.44f, .2f));
        pen.Circle(At(-.37f, .23f, -.01f), .016f);
        pen.Line(At(-.37f, .26f), At(-.37f, .295f));
        pen.Loop(At(-.37f, .295f), At(-.335f, .32f), At(-.37f, .345f), At(-.405f, .32f));
        pen.Line(At(.4f, .18f), At(.4f, .28f));
        pen.Ink = SketchPen.Coral;
        pen.Sun(At(.03f, .07f), .03f, 8);
        yield return null;

        // A note that gets higher and lower
        pen.On(3, 3);
        pen.Earth(EarthMiddle, .05f, Quaternion.Euler(-12, 0, -15), 15);
        for (var i = 1; i <= 5; i++)
            pen.Circle(EarthMiddle + Vector3.left * (.026f * i), .05f + .034f * i);
        pen.Ink = SketchPen.Coral;
        pen.Arrow(EarthMiddle + At(.27f, 0), EarthMiddle + At(.41f, 0), .045f);
        yield return null;

        // A tone slides past
        pen.On(4);
        pen.At(SlideStart + SlideDuration);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        foreach (var radius in new[] { .06f, .1f, .14f })
            pen.Circle(OnKeyboard(Working, .5f) + Vector3.up * .09f, radius, null, -52, 52);
        yield return null;

        _key = pen.In("Key");
        yield return null;
        pen.On(1, 3);
        pen.At(1.1f);
        DrawWorkingKey(pen);
        yield return null;
        pen.On(4);
        pen.At(SlideStart + SlideDuration);
        DrawWorkingKey(pen);
        yield return null;

        _note = pen.In("Note");
        yield return null;
        pen.On(1, 1);
        pen.At(1.5f);
        DrawNote(pen);
        yield return null;
        _tone = pen.In("Tone");
        yield return null;
        // Before it slides, and not after the key that answers it
        pen.On(4);
        pen.At(.1f);
        DrawNote(pen);
        yield return null;

        _string = pen.In("String", At(.05f, .23f));
        yield return null;
        pen.On(2, 2);
        pen.Width = SketchPen.Thin;
        pen.Path(part => At(Mathf.Lerp(-.35f, .35f, part), .03f * Mathf.Sin(part * Mathf.PI)), 40);
        pen.Back();
    }

    protected override void Move(int step, float inStep, float time)
    {
        var shift = step switch
        {
            2 => 3 * Between(inStep, 1.3f, 3.4f),
            3 => 1.5f + 1.5f * Mathf.Cos(Mathf.Max(0, inStep - SoundTime) * 1.5f),
            _ => 0
        };
        _key.localPosition = Lying * (Vector3.right * (shift * KeyWidth));

        // The string goes up and down, and comes to rest
        _string.localScale = new Vector3(1, Mathf.Cos(time * 26) * Mathf.Exp(-Mathf.Repeat(time, 3.2f) * .7f), 1);

        _note.localPosition = OnKeyboard(Working, .5f) + At(-.01f, .11f + .012f * Mathf.Sin(time * 2.4f));
        var slid = Between(inStep, SlideStart, SlideStart + SlideDuration);
        _tone.localPosition = OnKeyboard(Mathf.Lerp(0, Working, slid), .5f) + At(-.01f, .12f + .02f * Mathf.Abs(Mathf.Sin(slid * 26)));
        // Then there is an answer
        _tone.localScale = Vector3.one * (1 - Between(inStep, SlideStart + SlideDuration - .1f, SlideStart + SlideDuration + .2f));
    }

    /// <param name="key">Which one, from the left</param>
    /// <param name="far">From 0 to 1: how far from the player</param>
    private static Vector3 OnKeyboard(float key, float far)
    {
        // Up is away from the player, because it lies
        return Keyboard + Lying * new Vector3((key - (Keys - 1) / 2f) * KeyWidth, (far - .5f) * KeyLength);
    }

    private static void DrawWorkingKey(SketchPen pen)
    {
        var lifted = Lying * Vector3.back * .008f;
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        var corners = new[] { (-.5f, 0f), (-.5f, 1f), (.5f, 1f), (.5f, 0f) }.Select(corner => OnKeyboard(Working + corner.Item1, corner.Item2) + lifted).ToArray();
        pen.Patch(SketchPen.Coral, corners);
        pen.Line(corners.Append(corners[0]).ToArray());
    }

    private static void DrawNote(SketchPen pen)
    {
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Ball(At(-.016f, 0), .019f, SketchPen.Coral, false);
        pen.Line(At(.002f, .004f), At(.002f, .09f));
        pen.Curve(At(.002f, .09f), At(.018f, .07f), At(.032f, .06f), At(.03f, .036f));
    }

    private static void DrawEar(SketchPen pen, Vector3 middle, float size)
    {
        pen.Curve(middle + At(-.45f, .25f) * size, middle + At(-.38f, .8f) * size, middle + At(.05f, 1.02f) * size, middle + At(.5f, .7f) * size, middle + At(.48f, .15f) * size,
            middle + At(.2f, -.3f) * size, middle + At(.08f, -.8f) * size, middle + At(-.25f, -.95f) * size, middle + At(-.42f, -.62f) * size);
        pen.Curve(middle + At(-.16f, .32f) * size, middle + At(0, .66f) * size, middle + At(.24f, .48f) * size, middle + At(.14f, .12f) * size, middle + At(-.08f, -.08f) * size);
    }
}
