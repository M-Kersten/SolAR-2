using System;
using System.Globalization;
using System.Linq;
using UnityEngine;

/// <summary>What more than one drawing needs.</summary>
public static class SketchShapes
{
    /// <summary>For lines that are only there to make something round.</summary>
    private const float Faint = .42f;

    /// <summary>Latitude and longitude, in degrees. Just enough to recognise them.</summary>
    private static readonly string[] Coasts =
    {
        // Africa, Europe, South America and North America
        "35,-6 37,10 31,20 31,32 12,44 10,51 -5,40 -25,34 -34,20 -17,12 4,9 5,-7 14,-17 28,-12",
        "36,-8 43,-9 48,-4 53,7 58,8 62,5 70,25 66,42 47,40 41,28 37,23 45,13 38,16 43,4",
        "10,-72 5,-52 -6,-35 -23,-41 -38,-58 -54,-68 -30,-72 -15,-76 -2,-80",
        "60,-162 70,-150 68,-100 60,-66 45,-62 30,-81 25,-98 18,-95 24,-110 38,-123 55,-132"
    };

    public static Color Faintly(Color color) => new(color.r, color.g, color.b, Faint);

    /// <summary>The Earth, with some of its coasts.</summary>
    /// <param name="facing">This longitude is in front, in degrees</param>
    public static void Earth(this SketchPen pen, Vector3 middle, float radius, Quaternion turn, float facing = 0)
    {
        pen.Ball(middle, radius * .997f, SketchPen.Shade);
        var width = pen.Width;
        pen.Width = SketchPen.Thin;
        foreach (var coast in Coasts)
        {
            pen.Loop(coast.Split(' ').Select(place =>
            {
                var angles = place.Split(',').Select(angle => float.Parse(angle, CultureInfo.InvariantCulture)).ToArray();
                return middle + turn * OnBall(angles[0], angles[1] - facing) * radius;
            }).ToArray());
        }

        pen.Width = width;
    }

    /// <summary>Lines of latitude and longitude on a ball.</summary>
    public static void Grid(this SketchPen pen, Vector3 middle, float radius, Quaternion turn, int latitudes = 3, int longitudes = 4)
    {
        var (ink, width) = (pen.Ink, pen.Width);
        (pen.Ink, pen.Width) = (Faintly(ink), SketchPen.Thin);
        for (var i = 1; i <= latitudes; i++)
        {
            var latitude = 180f * i / (latitudes + 1) - 90;
            pen.Parallel(middle, radius, turn, latitude);
        }

        for (var i = 0; i < longitudes; i++)
        {
            var longitude = 180f * i / longitudes;
            pen.Path(part => middle + turn * Quaternion.Euler(0, longitude, 0) * SketchPen.OnCircle(365 * part) * radius, 60);
        }

        (pen.Ink, pen.Width) = (ink, width);
    }

    /// <summary>All the way round a ball, at one latitude.</summary>
    public static void Parallel(this SketchPen pen, Vector3 middle, float radius, Quaternion turn, float latitude)
    {
        pen.Path(part => middle + turn * OnBall(latitude, 365 * part) * radius, 60);
    }

    /// <summary>A circle on a ball, like a crater.</summary>
    /// <param name="size">Its own radius, in metres</param>
    public static void Spot(this SketchPen pen, Vector3 middle, float radius, float latitude, float longitude, float size)
    {
        var place = OnBall(latitude, longitude);
        var turn = Quaternion.LookRotation(-place);
        var away = size / radius;
        pen.Path(part => middle + (place * Mathf.Cos(away) + turn * SketchPen.OnCircle(365 * part) * Mathf.Sin(away)) * radius, size > .02f ? 26 : 14);
    }

    /// <summary>On a ball with a radius of 1. Longitude 0 is in front, and east is on the right.</summary>
    public static Vector3 OnBall(float latitude, float longitude)
    {
        var (up, aside) = (latitude * Mathf.Deg2Rad, longitude * Mathf.Deg2Rad);
        return new Vector3(Mathf.Cos(up) * Mathf.Sin(aside), Mathf.Sin(up), -Mathf.Cos(up) * Mathf.Cos(aside));
    }

    public static void Sun(this SketchPen pen, Vector3 middle, float radius, int rays = 9, float from = 0, float to = 360)
    {
        pen.Circle(middle, radius, null, from, to >= from + 360 ? to + 5 : to);
        for (var i = 0; i < rays; i++)
        {
            var direction = SketchPen.OnCircle(Mathf.Lerp(from, to, (i + .5f) / rays));
            pen.Line(middle + direction * (radius * 1.35f), middle + direction * (radius * (i % 2 == 0 ? 1.95f : 1.7f)));
        }
    }

    /// <summary>A line that goes up and down, like heat or a tone.</summary>
    public static void Wave(this SketchPen pen, Vector3 from, Vector3 to, float height, float waves)
    {
        var direction = (to - from).normalized;
        var aside = Vector3.Cross(direction, Vector3.forward).normalized;
        pen.Path(part =>
        {
            // It begins and ends straight
            var size = height * Mathf.Clamp01(Mathf.Min(part, 1 - part) * waves * 2);
            return Vector3.Lerp(from, to, part) + aside * (size * Mathf.Sin(part * waves * 2 * Mathf.PI));
        }, Mathf.RoundToInt(waves * 14));
    }

    /// <param name="foot">The middle of its ball</param>
    /// <param name="level">From 0 to 1</param>
    public static void Thermometer(this SketchPen pen, Vector3 foot, float height, float level, Color color, bool hasGlass = true)
    {
        const float radius = .022f;
        const float ball = .036f;
        if (hasGlass)
        {
            var angle = Mathf.Asin(radius / ball) * Mathf.Rad2Deg;
            pen.Circle(foot, ball, null, angle, 360 - angle);
            pen.Line(foot + new Vector3(-radius, ball * .8f), foot + new Vector3(-radius, height));
            pen.Circle(foot + Vector3.up * height, radius, null, -90, 90);
            pen.Line(foot + new Vector3(radius, height), foot + new Vector3(radius, ball * .8f));
            var width = pen.Width;
            pen.Width = SketchPen.Thin;
            for (var i = 2; i < 9; i++)
                pen.Line(foot + new Vector3(radius * 1.5f, height * i / 9), foot + new Vector3(radius * (i % 2 == 0 ? 2.6f : 2.1f), height * i / 9));
            pen.Width = width;
        }

        pen.Fill(foot, Mathf.Lerp(ball, height, level), color);
    }

    /// <summary>What is in a thermometer.</summary>
    public static void Fill(this SketchPen pen, Vector3 foot, float height, Color color)
    {
        var (ink, width) = (pen.Ink, pen.Width);
        pen.Ink = color;
        pen.Width = .042f;
        pen.Line(foot, foot + Vector3.up * .001f);
        pen.Width = .018f;
        pen.Line(foot, foot + Vector3.up * height);
        (pen.Ink, pen.Width) = (ink, width);
    }

    /// <summary>The edge of a photo.</summary>
    public static void Frame(this SketchPen pen, Vector3 middle, float width, float height)
    {
        var (x, y) = (width / 2, height / 2);
        pen.Line(middle + new Vector3(-x, y), middle + new Vector3(x, y), middle + new Vector3(x, -y), middle + new Vector3(-x, -y), middle + new Vector3(-x, y));
    }

    /// <summary>Somebody who stands there, as a few lines.</summary>
    public static void Person(this SketchPen pen, Vector3 foot, float height)
    {
        Vector3 Place(float x, float y) => foot + new Vector3(x, y) * height;
        pen.Circle(Place(0, .9f), .085f * height);
        pen.Curve(Place(-.2f, .46f), Place(-.155f, .64f), Place(-.1f, .775f), Place(0, .8f), Place(.1f, .775f), Place(.155f, .64f), Place(.2f, .46f));
        pen.Line(Place(-.095f, .72f), Place(-.085f, .46f), Place(-.09f, .015f), Place(-.14f, 0));
        pen.Line(Place(.095f, .72f), Place(.085f, .46f), Place(.09f, .015f), Place(.14f, 0));
        pen.Line(Place(-.02f, .015f), Place(0, .42f), Place(.02f, .015f));
    }

    /// <summary>A round dish that listens.</summary>
    /// <param name="turn">Z goes to what it listens to</param>
    public static void Dish(this SketchPen pen, Vector3 middle, Quaternion turn, float radius, Color wash)
    {
        // Its axis is that of something turned, so that goes along Z
        var lie = turn * Quaternion.Euler(90, 0, 0);
        var profile = Enumerable.Range(0, 9).Select(i => i / 8f).Select(part => new Vector2(radius * (1 - part), .36f * radius * (1 - part) * (1 - part))).ToArray();
        pen.Turned(middle, lie, profile, wash, 32);
        pen.Path(part => middle + lie * (Quaternion.Euler(0, 365 * part, 0) * new Vector3(radius, .36f * radius)), 40);
        var focus = middle + turn * Vector3.forward * (.72f * radius);
        var width = pen.Width;
        pen.Width = SketchPen.Thin;
        for (var leg = 0; leg < 3; leg++)
            pen.Line(middle + lie * (Quaternion.Euler(0, 120 * leg + 30, 0) * new Vector3(radius * .8f, .36f * radius * .64f)), focus);
        pen.Width = width;
    }

    /// <summary>Wherever these circles and bars are. For what is filled with lines.</summary>
    public static bool IsIn(Vector2 place, params (Vector2 From, Vector2 To, float Radius)[] bars)
    {
        foreach (var (from, to, radius) in bars)
        {
            var along = to - from;
            var part = along.sqrMagnitude > 0 ? Mathf.Clamp01(Vector2.Dot(place - from, along) / along.sqrMagnitude) : 0;
            if ((place - from - along * part).sqrMagnitude < radius * radius)
                return true;
        }

        return false;
    }

    /// <summary>Horizontal lines, everywhere where something is.</summary>
    public static void Rows(this SketchPen pen, Vector3 middle, Vector2 size, int rows, Func<Vector2, bool> isIn, Func<int, bool> isShown = null)
    {
        const int steps = 90;
        for (var row = 0; row < rows; row++)
        {
            if (isShown != null && !isShown(row))
                continue;

            var y = size.y * (.5f - (row + .5f) / rows);
            float? start = null;
            for (var step = 0; step <= steps + 1; step++)
            {
                var x = size.x * ((float)step / steps - .5f);
                var isHere = step <= steps && isIn(new Vector2(x, y));
                if (isHere)
                    start ??= x;
                else if (start is { } from)
                {
                    pen.Line(middle + new Vector3(from, y), middle + new Vector3(Mathf.Max(x - size.x / steps, from + .002f), y));
                    start = null;
                }
            }
        }
    }
}
