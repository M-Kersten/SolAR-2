using System.Collections;
using UnityEngine;

/// <summary>Why Sputnik doesn't fall down: it does, but the Earth is round.</summary>
public class OrbitSketch : SketchView
{
    // Close by: where Sputnik is, and how much it falls
    private const float Start = -.42f;
    private const float Straight = .22f;
    private const float Falling = .36f;
    private const float AboveGround = .25f;

    // From far away
    private const float EarthRadius = .2f;
    private const float OrbitRadius = .315f;
    private const float OrbitDuration = 5;
    private static readonly Quaternion OrbitTurn = Quaternion.Euler(-17, 0, 14);

    // The drawing of Newton
    private const float Globe = .2f;
    private const float Peak = .3f;
    private static readonly Vector3 GlobeMiddle = new(0, -.05f);
    /// <summary>How far round each ball gets, in degrees.</summary>
    private static readonly float[] Shots = { 48, 118, 360 };
    private static readonly float[] ShotStarts = { .9f, 1.9f, 3.2f };
    private static readonly float[] ShotDurations = { .8f, 1.3f, 2.6f };

    private Transform _sputnik;
    private Transform _pull;
    private Transform _ball;

    protected override IEnumerator Draw(SketchPen pen)
    {
        // Amsterdam, Paris, and one minute
        pen.On(0, 0);
        pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), Ground(Mathf.Lerp(-.54f, .54f, part))), 40);
        DrawCanalHouse(pen, At(-.4f, Ground(-.4f)), .125f, .24f);
        DrawCanalHouse(pen, At(-.275f, Ground(-.275f), .03f), .1f, .19f);
        DrawEiffelTower(pen, At(.36f, Ground(.36f)), .36f);
        pen.Width = SketchPen.Thin;
        pen.Dashes(.035f);
        pen.Path(part => Above(part), 40);
        yield return null;
        pen.On(0, 0);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Write("1 min", At(.01f, -.08f), .12f);
        yield return null;

        // It falls
        pen.On(1, 2);
        pen.Width = SketchPen.Thin;
        pen.Dashes(.035f);
        pen.Line(At(Start, Straight), At(.5f, Straight));
        pen.Solid();
        pen.Width = SketchPen.Normal;
        pen.Path(part => Fall(part), 40);
        yield return null;
        pen.On(1, 1);
        pen.At(1.2f);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        foreach (var x in new[] { -.02f, .22f, .44f })
            pen.Arrow(At(x, Straight - .008f), At(x, FallAt(x) + .008f), .034f);
        pen.Write("4 m", At(.3f, Straight + .03f), .1f);
        yield return null;

        // And the ground goes down with it
        pen.On(2, 2);
        pen.Width = SketchPen.Thick;
        pen.Path(part => At(Mathf.Lerp(-.54f, .54f, part), FallAt(Mathf.Lerp(-.54f, .54f, part)) - AboveGround), 44);
        pen.Width = SketchPen.Thin;
        foreach (var x in new[] { -.3f, -.245f, .17f })
            DrawTree(pen, At(x, FallAt(x) - AboveGround), x < 0 ? .07f : .055f);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Normal;
        foreach (var x in new[] { -.13f, .32f })
        {
            pen.Arrow(At(x, FallAt(x) - AboveGround * .5f), At(x, FallAt(x) - .012f), .026f);
            pen.Arrow(At(x, FallAt(x) - AboveGround * .5f), At(x, FallAt(x) - AboveGround + .012f), .026f);
        }
        yield return null;

        // All the way round
        pen.On(3, 3);
        pen.Earth(Vector3.zero, EarthRadius, Quaternion.Euler(-12, 0, -12), 10);
        pen.Width = SketchPen.Normal;
        pen.Path(part => OnOrbit(360 * part), 90);
        yield return null;

        // The cannon of Newton
        pen.On(4);
        pen.Ball(GlobeMiddle, Globe, SketchPen.Shade);
        pen.Grid(GlobeMiddle, Globe, Quaternion.Euler(-14, 20, 0), 3, 3);
        pen.Line(GlobeMiddle + At(-.085f, Globe * .9f), GlobeMiddle + At(-.05f, Globe * 1.14f), GlobeMiddle + At(-.03f, Peak - .03f), GlobeMiddle + At(.03f, Peak - .03f), GlobeMiddle + At(.055f, Globe * 1.12f),
            GlobeMiddle + At(.085f, Globe * .9f));
        DrawCannon(pen, GlobeMiddle + At(0, Peak));
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Dashes(.034f);
        for (var i = 0; i < Shots.Length; i++)
        {
            pen.At(ShotStarts[i]);
            var shot = i;
            pen.Path(part => Shot(shot, part), 70);
        }
        yield return null;

        _sputnik = pen.In("Sputnik");
        DrawSputnik(pen);
        yield return null;
        _pull = pen.In("Pull");
        yield return null;
        pen.On(3, 3);
        pen.Ink = SketchPen.Coral;
        pen.Width = SketchPen.Thick;
        pen.Arrow(Vector3.down * .026f, Vector3.down * .088f, .03f);
        yield return null;
        _ball = pen.In("Cannonball");
        yield return null;
        pen.On(4);
        pen.At(ShotStarts[0]);
        pen.Ball(Vector3.zero, .019f, SketchPen.Coral, false);
    }

    protected override void Move(int step, float inStep, float time)
    {
        switch (step)
        {
            case 0:
                // It rushes past again and again
                var pass = Mathf.Repeat(inStep - .8f, 2.2f) / 1.5f;
                _sputnik.localPosition = Above(Mathf.Clamp01(inStep < .8f ? 0 : pass));
                _sputnik.localRotation = Quaternion.Euler(0, 0, 14 * (.5f - Mathf.Clamp01(pass)));
                _sputnik.localScale = Vector3.one * Mathf.Clamp01(Mathf.Min(pass * 8, (1.06f - pass) * 8));
                break;
            case 1 or 2:
                var fallen = Mathf.Repeat(Mathf.Max(0, inStep - .5f), 5) / 3.4f;
                _sputnik.localPosition = Fall(Mathf.Clamp01(fallen));
                _sputnik.localRotation = Quaternion.Euler(0, 0, -34 * Mathf.Clamp01(fallen));
                _sputnik.localScale = Vector3.one * Mathf.Clamp01((1.46f - fallen) * 8);
                break;
            case 3:
                var angle = inStep / OrbitDuration * 360 - 60;
                _sputnik.localPosition = OnOrbit(angle);
                _sputnik.localRotation = Quaternion.LookRotation(Vector3.forward, OnOrbit(angle).normalized);
                _sputnik.localScale = Vector3.one;
                _pull.localPosition = _sputnik.localPosition;
                _pull.localRotation = Quaternion.LookRotation(Vector3.Cross(Vector3.right, OnOrbit(angle)).normalized + Vector3.forward * .001f, OnOrbit(angle));
                break;
            default:
                _sputnik.localScale = Vector3.zero;
                MoveBall(inStep);
                break;
        }
    }

    private void MoveBall(float time)
    {
        for (var i = Shots.Length - 1; i >= 0; i--)
        {
            if (time < ShotStarts[i] && i > 0)
                continue;

            var part = (time - ShotStarts[i]) / ShotDurations[i];
            _ball.localPosition = Shot(i, Shots[i] >= 360 ? Mathf.Repeat(Mathf.Max(0, part), 1) : Mathf.Clamp01(part));
            return;
        }
    }

    private static float Ground(float x) => -.2f - .22f * x * x;

    private static Vector3 Above(float part)
    {
        var x = Mathf.Lerp(-.52f, .52f, part);
        return At(x, .29f - .22f * x * x);
    }

    private static float FallAt(float x) => Straight - (x > Start ? Falling * (x - Start) * (x - Start) : 0);

    private static Vector3 Fall(float part)
    {
        var x = Mathf.Lerp(Start, .5f, part);
        return At(x, FallAt(x));
    }

    private static Vector3 OnOrbit(float angle) => OrbitTurn * (Quaternion.Euler(0, -angle, 0) * Vector3.back * OrbitRadius);

    private static Vector3 Shot(int shot, float part)
    {
        var angle = Shots[shot] * part;
        var radius = Shots[shot] >= 360 ? Peak : Mathf.Lerp(Peak, Globe, part * part);
        return GlobeMiddle + SketchPen.OnCircle(angle) * radius;
    }

    private static void DrawSputnik(SketchPen pen)
    {
        pen.On(0, 3);
        pen.Ball(Vector3.zero, .022f, SketchPen.Shade);
        pen.Width = SketchPen.Thin;
        foreach (var (y, z) in new[] { (.03f, -.02f), (-.03f, -.02f), (.022f, .03f), (-.022f, .03f) })
            pen.Line(At(-.016f, y * .45f, z * .4f), At(-.1f, y, z));
    }

    private static void DrawCanalHouse(SketchPen pen, Vector3 foot, float width, float height)
    {
        pen.Width = SketchPen.Normal;
        var half = width / 2;
        var wall = height * .72f;
        pen.Line(foot + At(-half, -.01f), foot + At(-half, wall), foot + At(-half * .7f, wall), foot + At(-half * .7f, wall + height * .1f),
            foot + At(-half * .35f, wall + height * .1f), foot + At(-half * .35f, height), foot + At(half * .35f, height),
            foot + At(half * .35f, wall + height * .1f), foot + At(half * .7f, wall + height * .1f), foot + At(half * .7f, wall),
            foot + At(half, wall), foot + At(half, -.01f));
        pen.Width = SketchPen.Thin;
        foreach (var y in new[] { .36f, .56f })
        foreach (var x in new[] { -.42f, .42f })
            pen.Frame(foot + At(half * x, height * y), width * .2f, height * .12f);
        pen.Line(foot + At(-half * .25f, 0), foot + At(-half * .25f, height * .22f), foot + At(half * .25f, height * .22f), foot + At(half * .25f, 0));
    }

    private static void DrawEiffelTower(SketchPen pen, Vector3 foot, float height)
    {
        pen.Width = SketchPen.Normal;
        foreach (var (z, size) in new[] { (-.02f, 1f), (.04f, .93f) })
        {
            foreach (var side in new[] { -1, 1 })
            {
                pen.Curve(foot + At(side * .3f * height * size, 0, z), foot + At(side * .165f * height * size, .24f * height, z * .7f),
                    foot + At(side * .075f * height * size, .5f * height, z * .4f), foot + At(side * .022f * height, .78f * height, z * .2f), foot + At(0, height));
            }

            pen.Width = SketchPen.Thin;
        }

        pen.Curve(foot + At(-.2f * height, 0, -.02f), foot + At(-.11f * height, .13f * height, -.02f), foot + At(0, .18f * height, -.02f),
            foot + At(.11f * height, .13f * height, -.02f), foot + At(.2f * height, 0, -.02f));
        pen.Line(foot + At(-.19f * height, .24f * height, -.02f), foot + At(.19f * height, .24f * height, -.02f));
        pen.Line(foot + At(-.095f * height, .5f * height, -.02f), foot + At(.095f * height, .5f * height, -.02f));
        for (var i = 0; i < 4; i++)
        {
            var (low, high) = (.5f + .09f * i, .59f + .09f * i);
            var (wide, narrow) = (.07f - .014f * i, .056f - .014f * i);
            pen.Line(foot + At(-wide * height, low * height, -.01f), foot + At(narrow * height, high * height, -.01f));
            pen.Line(foot + At(wide * height, low * height, -.01f), foot + At(-narrow * height, high * height, -.01f));
        }
    }

    private static void DrawTree(SketchPen pen, Vector3 foot, float height)
    {
        pen.Line(foot, foot + Vector3.up * (.45f * height));
        pen.Circle(foot + Vector3.up * (.7f * height), .3f * height);
    }

    private static void DrawCannon(SketchPen pen, Vector3 middle)
    {
        pen.Width = .032f;
        pen.Line(middle + At(-.05f, -.004f), middle + At(.045f, .006f));
        pen.Width = SketchPen.Normal;
        pen.Circle(middle + At(-.02f, -.016f, -.02f), .022f);
    }
}
