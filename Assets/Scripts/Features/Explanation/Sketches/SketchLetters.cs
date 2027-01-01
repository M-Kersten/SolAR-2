using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

/// <summary>
/// How a pen writes numbers, and the few letters that are the same in every language. A letter is one high, and everything is
/// seen from the left of its foot.
/// </summary>
public static class SketchLetters
{
    private const float Small = .58f;
    private const float Lowered = -.22f;
    /// <summary>Behind this a stroke is smooth. Otherwise it goes straight from point to point.</summary>
    private const char SmoothSign = '~';

    /// <summary>How wide, and then every stroke.</summary>
    private static readonly Dictionary<char, (float Width, string[] Strokes)> Letters = new()
    {
        ['0'] = (.76f, new[] { "~.32,1 .52,.84 .58,.45 .47,.08 .28,0 .09,.13 .04,.52 .13,.9 .34,1" }),
        ['1'] = (.56f, new[] { ".08,.76 .32,1 .32,0" }),
        ['2'] = (.74f, new[] { "~.06,.77 .17,.96 .4,.98 .53,.8 .46,.54 .22,.22 .04,.01", ".04,.01 .6,.01" }),
        ['3'] = (.72f, new[] { "~.07,.9 .27,1 .49,.9 .48,.66 .22,.54", "~.22,.54 .5,.46 .56,.2 .36,.01 .05,.09" }),
        ['4'] = (.78f, new[] { ".44,0 .44,1 .03,.3 .64,.3" }),
        ['5'] = (.74f, new[] { ".54,1 .15,1 .11,.55", "~.11,.55 .33,.63 .54,.48 .54,.17 .32,0 .04,.08" }),
        ['6'] = (.74f, new[] { "~.5,.97 .26,.82 .08,.48 .08,.15 .29,0 .52,.13 .53,.38 .34,.53 .1,.37" }),
        ['7'] = (.7f, new[] { ".04,1 .58,1 .22,0" }),
        ['8'] = (.74f, new[] { "~.42,.56 .52,.78 .3,1 .09,.8 .22,.58 .5,.36 .5,.1 .29,0 .07,.12 .1,.38 .42,.56" }),
        ['9'] = (.74f, new[] { "~.52,.66 .33,.47 .1,.6 .1,.87 .32,1 .52,.87 .54,.55 .4,.18 .14,.02" }),
        ['°'] = (.36f, new[] { "~.15,1 .25,.89 .15,.77 .05,.89 .16,1" }),
        ['−'] = (.62f, new[] { ".06,.46 .46,.46" }),
        ['+'] = (.66f, new[] { ".06,.46 .5,.46", ".28,.23 .28,.69" }),
        ['×'] = (.66f, new[] { ".1,.2 .5,.62", ".5,.2 .1,.62" }),
        ['%'] = (.9f, new[] { "~.16,1 .28,.84 .18,.64 .05,.8 .17,1", ".66,1 .14,0", "~.64,.36 .76,.2 .66,0 .53,.16 .65,.36" }),
        ['<'] = (.64f, new[] { ".5,.76 .08,.46 .5,.16" }),
        ['?'] = (.68f, new[] { "~.06,.78 .22,.98 .46,.93 .5,.68 .31,.47 .28,.26", ".28,.05 .285,.03" }),
        ['C'] = (.8f, new[] { "~.62,.82 .42,1 .14,.86 .05,.45 .18,.07 .42,0 .64,.16" }),
        ['H'] = (.78f, new[] { ".08,1 .08,0", ".58,1 .58,0", ".08,.52 .58,.52" }),
        ['O'] = (.88f, new[] { "~.38,1 .64,.82 .7,.45 .56,.07 .36,0 .12,.14 .05,.52 .16,.9 .4,1" }),
        ['k'] = (.62f, new[] { ".09,1 .09,0", ".46,.62 .1,.27", ".2,.36 .5,0" }),
        ['m'] = (.94f, new[] { ".08,.62 .08,0", "~.08,.4 .2,.6 .34,.58 .42,.42 .42,0", "~.42,.4 .55,.6 .69,.58 .77,.42 .77,0" }),
        ['n'] = (.6f, new[] { ".08,.62 .08,0", "~.08,.4 .2,.6 .36,.58 .43,.42 .43,0" }),
        ['i'] = (.28f, new[] { ".1,.62 .1,0", ".1,.84 .105,.82" }),
        ['s'] = (.52f, new[] { "~.4,.54 .24,.62 .09,.5 .22,.34 .4,.18 .24,0 .05,.07" }),
        [' '] = (.34f, Array.Empty<string>())
    };

    private static readonly Dictionary<char, (bool, Vector2[])[]> Read = new();

    public static float WidthOf(char letter) => letter == '₂' ? WidthOf('2') * Small : Letters[letter].Width;

    public static (bool IsSmooth, Vector2[] Points)[] StrokesOf(char letter)
    {
        if (!Read.TryGetValue(letter, out var strokes))
            Read[letter] = strokes = letter == '₂' ? Lower(StrokesOf('2')) : Letters[letter].Strokes.Select(ReadStroke).ToArray();
        return strokes;
    }

    private static (bool, Vector2[])[] Lower((bool IsSmooth, Vector2[] Points)[] strokes)
    {
        return strokes.Select(stroke => (stroke.IsSmooth, stroke.Points.Select(point => point * Small + Vector2.up * Lowered).ToArray())).ToArray();
    }

    private static (bool, Vector2[]) ReadStroke(string stroke)
    {
        var points = stroke.TrimStart(SmoothSign).Split(' ').Select(point =>
        {
            var numbers = point.Split(',').Select(number => float.Parse(number, CultureInfo.InvariantCulture)).ToArray();
            return new Vector2(numbers[0], numbers[1]);
        });
        return (stroke[0] == SmoothSign, points.ToArray());
    }
}
