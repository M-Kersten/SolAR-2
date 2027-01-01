using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>How a camera that spins all the time still makes a photo.</summary>
public class StripsSketch : SketchView
{
    private static readonly Vector3 JunoPlace = new(-.34f, .04f);
    private static readonly Vector3 Photo = new(.19f, .03f);
    private static readonly Vector2 PhotoSize = new(.62f, .46f);
    private const int Rows = 18;
    private const int Colors = 3;
    private const float StripTime = .16f;
    /// <summary>For three photos next to each other.</summary>
    private const float Smaller = .8f;

    /// <summary>The player and the robot, who wave. As circles and bars, from the middle of the photo.</summary>
    private static readonly (Vector2, Vector2, float)[] Friends =
    {
        // The player
        (new Vector2(-.13f, .092f), new Vector2(-.13f, .096f), .058f),
        (new Vector2(-.13f, -.045f), new Vector2(-.13f, -.32f), .06f),
        (new Vector2(-.18f, -.035f), new Vector2(-.258f, .07f), .019f),
        (new Vector2(-.265f, .1f), new Vector2(-.268f, .11f), .025f),
        (new Vector2(-.08f, -.045f), new Vector2(-.035f, -.13f), .018f),
        // The robot floats beside them, with its wide head, its antenna and its fins
        (new Vector2(.095f, .065f), new Vector2(.172f, .065f), .066f),
        (new Vector2(.1f, .13f), new Vector2(.085f, .182f), .008f),
        (new Vector2(.083f, .192f), new Vector2(.083f, .192f), .015f),
        (new Vector2(.133f, -.072f), new Vector2(.133f, -.1f), .052f),
        (new Vector2(.102f, -.14f), new Vector2(.085f, -.178f), .013f),
        (new Vector2(.164f, -.14f), new Vector2(.181f, -.178f), .013f),
        (new Vector2(.19f, -.06f), new Vector2(.25f, .02f), .017f),
        (new Vector2(.258f, .045f), new Vector2(.262f, .055f), .022f),
        (new Vector2(.08f, -.065f), new Vector2(.045f, -.12f), .016f)
    };

    /// <summary>Their eyes and mouths. The eyes of the robot laugh.</summary>
    private static readonly (Vector2, Vector2, float)[] Faces =
    {
        (new Vector2(-.15f, .104f), new Vector2(-.15f, .108f), .0095f), (new Vector2(-.11f, .104f), new Vector2(-.11f, .108f), .0095f),
        (new Vector2(-.15f, .07f), new Vector2(-.13f, .062f), .0075f), (new Vector2(-.13f, .062f), new Vector2(-.11f, .07f), .0075f),
        (new Vector2(.085f, .057f), new Vector2(.101f, .08f), .0085f), (new Vector2(.101f, .08f), new Vector2(.117f, .057f), .0085f),
        (new Vector2(.15f, .057f), new Vector2(.166f, .08f), .0085f), (new Vector2(.166f, .08f), new Vector2(.182f, .057f), .0085f)
    };

    private Transform _juno;
    private Transform[] _copies;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // A smear
        pen.On(0, 2);
        pen.Frame(Photo, PhotoSize.x, PhotoSize.y);
        yield return null;
        pen.On(0, 0);
        for (var i = 0; i < 11; i++)
        {
            pen.Ink = i % 3 == 1 ? SketchShapes.Faintly(SketchPen.Cream) : SketchPen.Cream;
            pen.Width = i % 2 == 0 ? SketchPen.Thick : SketchPen.Thin;
            var start = i * 77 % 360;
            pen.Circle(Photo, .03f + .018f * i, null, start, start + 130 + 23 * (i % 4));
        }
        yield return null;

        // Strip by strip
        pen.On(1, 1);
        for (var row = 0; row < Rows; row++)
        {
            var shown = row;
            pen.At(.4f + StripTime * row);
            pen.Width = .011f;
            pen.Rows(Photo, PhotoSize, Rows, place => SketchShapes.IsIn(place, Friends), i => i == shown);
        }
        yield return null;

        // Each has one colour
        pen.On(2, 2);
        pen.Width = .011f;
        for (var color = 0; color < Colors; color++)
        {
            var mine = color;
            pen.Ink = ColorOf(color);
            pen.At(.1f);
            pen.Rows(Photo, PhotoSize, Rows, place => SketchShapes.IsIn(place, Friends), row => row % Colors == mine);
        }
        yield return null;

        // The photo at home
        pen.On(4);
        pen.Frame(At(0, .07f), .66f, .46f);
        pen.Width = SketchPen.Normal;
        pen.Line(At(-.33f, -.16f), At(-.44f, -.33f, -.16f), At(.44f, -.33f, -.16f), At(.33f, -.16f));
        pen.Width = SketchPen.Thin;
        for (var row = 1; row < 5; row++)
        {
            var part = row / 5.2f;
            var (half, y, z) = (Mathf.Lerp(.29f, .385f, part), Mathf.Lerp(-.16f, -.33f, part), -.16f * part);
            pen.Dashes(.045f);
            pen.Line(At(-half, y, z), At(half, y, z));
        }
        yield return null;

        pen.On(4);
        pen.Width = .0135f;
        pen.Rows(At(0, .07f), new Vector2(.62f, .44f), 34, place => SketchShapes.IsIn(place, Friends) && !SketchShapes.IsIn(place, Faces));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Normal;
        pen.Line(At(.24f, -.02f, -.01f), At(.24f, -.105f, -.01f), At(.262f, -.083f, -.01f), At(.3f, -.083f, -.01f), At(.24f, -.02f, -.01f));
        yield return null;

        _juno = pen.In("Juno", JunoPlace);
        yield return null;
        pen.On(0, 2);
        pen.Turned(Vector3.zero, Quaternion.Euler(90, 0, 0), new[] { new Vector2(0, .03f), new Vector2(.05f, .03f), new Vector2(.05f, -.03f), new Vector2(0, -.03f) }, SketchPen.Shade, 6, 0, true);
        pen.Line(Enumerable.Range(0, 7).Select(i => SketchPen.OnCircle(60 * i + 30) * .05f + Vector3.back * .031f).ToArray());
        pen.Circle(Vector3.back * .05f, .028f);
        foreach (var angle in new[] { 0, 120, 240 })
        {
            var turn = Quaternion.Euler(0, 0, -angle);
            pen.Line(new[] { At(-.027f, .055f), At(-.027f, .19f), At(.027f, .19f), At(.027f, .055f), At(-.027f, .055f) }.Select(place => turn * place).ToArray());
            pen.Width = SketchPen.Thin;
            pen.Line(turn * At(0, .055f), turn * At(0, .19f));
            foreach (var y in new[] { .1f, .145f })
                pen.Line(turn * At(-.027f, y), turn * At(.027f, y));
            pen.Width = SketchPen.Normal;
        }
        yield return null;

        // Three photos in one colour slide together
        _copies = Enumerable.Range(0, Colors).Select(color =>
        {
            var copy = pen.In("Copy");
            pen.On(3, 3);
            pen.At(.1f + .25f * color);
            pen.Ink = ColorOf(color);
            pen.Frame(Vector3.zero, PhotoSize.x * Smaller, PhotoSize.y * Smaller);
            pen.Width = .0095f;
            pen.Rows(Vector3.zero, PhotoSize * Smaller, 27, place => SketchShapes.IsIn(place / Smaller, Friends), row => row % Colors == color);
            return copy;
        }).ToArray();
        pen.Back();
    }

    protected override void Move(int step, float inStep, float time)
    {
        _juno.localRotation = Quaternion.Euler(0, -18, 0) * Quaternion.Euler(0, 0, -time * 34);
        var apart = 1 - Between(inStep, 1.5f, 3.4f);
        for (var i = 0; i < _copies.Length; i++)
            _copies[i].localPosition = At(.27f, .07f, .1f) * ((i - 1) * apart) + Vector3.back * (.002f * i);
    }

    private static Color ColorOf(int color) => new[] { SketchPen.Red, SketchPen.Green, SketchPen.Blue }[color];
}
