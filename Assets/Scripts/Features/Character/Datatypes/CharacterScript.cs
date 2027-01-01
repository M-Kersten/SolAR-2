using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

/// <summary>
/// The text file next to the model of a character. It says how the character moves, which moods it has and what it does.
/// Docs/Characters/README.md explains how to write one.
/// </summary>
public class CharacterScript
{
    private static readonly char[] Spaces = { ' ', '\t' };

    private readonly string _file;
    private readonly Dictionary<string, Mood> _moods = new();
    private readonly Dictionary<string, List<Beat[]>> _stories = new();

    /// <summary>The parts that turn to the player, and how far: X turns, Y nods. The first one turns first.</summary>
    public readonly List<(string Part, Vector2 Reach)> Neck = new();
    /// <summary>How far every eye can turn.</summary>
    public readonly Dictionary<string, float> Eyes = new();
    /// <summary>Lids that close together. Someone who rides along has its own.</summary>
    public readonly List<string[]> Blinks = new();
    /// <summary>What drives a part: X is the speed, and with Y at 1 it stops at the goal. With less it swings past it.</summary>
    public readonly Dictionary<string, Vector2> Springs = new();
    /// <summary>How it differs from the others while it does nothing special: Breath in seconds, and Depth and Nod, that are 1 for most.</summary>
    public readonly Dictionary<string, float> Temper = new();
    /// <summary>For parts that only go up and down, like a wing: the direction that they point, in degrees to the left.</summary>
    public readonly Dictionary<string, float> Headings = new();

    public CharacterScript(TextAsset text)
    {
        _file = text.name;
        var chapter = "";
        foreach (var line in text.text.Split('\n').Select(line => line.Trim()))
        {
            if (line.Length == 0 || line[0] == '#')
                continue;

            if (line[0] == '[')
            {
                chapter = line.Trim('[', ']');
                continue;
            }

            var colon = line.IndexOf(':');
            if (colon < 0)
                throw Mistake($"'{line}' has no colon");

            Read(chapter, line[..colon], line[(colon + 1)..].Split(',').Select(item => item.Split(Spaces, StringSplitOptions.RemoveEmptyEntries)));
        }

        foreach (var beat in _stories.Values.SelectMany(versions => versions).SelectMany(beats => beats))
            MoodOf(beat.Mood);
    }

    /// <summary>Every part that does something.</summary>
    public HashSet<string> Parts => _moods.Values.SelectMany(mood => mood.Parts.Keys)
        .Concat(Neck.Select(part => part.Part)).Concat(Eyes.Keys).Concat(Blinks.SelectMany(lids => lids))
        .ToHashSet();

    public Mood MoodOf(string name) => _moods.TryGetValue(name, out var mood) ? mood : throw Mistake($"there is no mood '{name}'");

    /// <summary>A story can have more versions, for one after the other.</summary>
    public IReadOnlyList<Beat[]> StoriesOf(string name) => _stories.TryGetValue(name, out var versions) ? versions : throw Mistake($"there is no story '{name}'");

    private void Read(string chapter, string name, IEnumerable<string[]> items)
    {
        switch (chapter)
        {
            case "Body":
                foreach (var item in items)
                    ReadBody(name, item);
                break;
            case "Stories":
                if (!_stories.ContainsKey(name))
                    _stories[name] = new List<Beat[]>();
                _stories[name].Add(items.Select(item => new Beat(item[0], Range(item[1]))).ToArray());
                break;
            case "Moods":
                var mood = _moods[name] = new Mood();
                foreach (var item in items)
                    ReadMood(mood, item);
                break;
            default:
                throw Mistake($"'{chapter}' is not Body, Stories or Moods");
        }
    }

    private void ReadBody(string name, string[] item)
    {
        switch (name)
        {
            case "Neck":
                Neck.Add((item[0], new Vector2(Number(item[1]), Number(item[2]))));
                break;
            case "Eyes":
                Eyes[item[0]] = Number(item[1]);
                break;
            case "Blinks":
                Blinks.Add(item);
                break;
            case "Springs":
                Springs[item[0]] = new Vector2(Number(item[1]), Number(item[2]));
                break;
            case "Temper":
                Temper[item[0]] = Number(item[1]);
                break;
            default:
                throw Mistake($"'{name}' is not something of a body");
        }
    }

    private void ReadMood(Mood mood, string[] item)
    {
        var word = item[0];
        var equals = word.IndexOf('=');
        if (item.Length == 1)
        {
            ReadSetting(mood, equals < 0 ? word : word[..equals], equals < 0 ? null : word[(equals + 1)..]);
            return;
        }

        var part = word.TrimStart('~', '+');
        var pose = mood.Parts.GetValueOrDefault(part);
        var isSway = word[0] == '~';
        if (item[1][0] == '@')
        {
            Headings[part] = Number(item[1][1..]);
            pose.Angles.x = Number(item[2]);
        }
        else
        {
            var value = new Vector3(Number(item[1]), Number(item[2]), Number(item[3]));
            if (word.Contains('+'))
                (isSway ? ref pose.SwayMove : ref pose.Move) = value;
            else
                (isSway ? ref pose.Sway : ref pose.Angles) = value;
        }

        mood.Parts[part] = pose;
    }

    private void ReadSetting(Mood mood, string name, string value)
    {
        switch (name)
        {
            case "Looks":
                mood.LooksAtPlayer = true;
                mood.LookingEye = value;
                break;
            case "PupilWide":
                mood.Pupil = Number(value);
                break;
            case "PupilSmall":
                mood.Pupil = -Number(value);
                break;
            case "Swing":
                mood.SwaySpeed = Number(value);
                break;
            case "Spin":
                mood.Spin = Number(value);
                break;
            case "Bursts":
                mood.Bursts = Number(value);
                break;
            case "Quick":
                mood.IsQuick = true;
                break;
            case "Still":
                mood.IsStill = true;
                break;
            default:
                throw Mistake($"'{name}' is not something of a mood");
        }
    }

    /// <summary>"4" or "9-14", in seconds.</summary>
    private Vector2 Range(string text)
    {
        var ends = text.Split('-');
        return new Vector2(Number(ends[0]), Number(ends[^1]));
    }

    /// <summary>With a point, also on a device where a decimal has a comma.</summary>
    private float Number(string text)
    {
        return float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out var number) ? number : throw Mistake($"'{text}' is not a number");
    }

    private FormatException Mistake(string what) => new($"In the script of {_file}, {what}.");
}
