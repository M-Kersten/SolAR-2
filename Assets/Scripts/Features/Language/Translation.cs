using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Everything that the player reads or hears, in the language that they chose. The game is written in English, and a line of
/// English is also how you find the same line in another language. So a line that nobody has translated yet stays English.
/// </summary>
public static class Translation
{
    private const string Folder = "Languages/";
    private const string EnglishLoudness = "VoiceLoudness";
    private const string Answer = "> ";
    private const string Comment = "#";

    private static readonly Dictionary<string, string> Words = new();
    private static readonly Dictionary<string, AudioClip> Voices = new();
    private static readonly Dictionary<string, Texture2D> Pictures = new();
    private static readonly HashSet<string> Missing = new();
    private static bool _isEnglish = true;

    /// <summary>How loud the voices in this language are, for <see cref="VoiceLoudness"/>.</summary>
    public static TextAsset Loudness { get; private set; }

    internal static void Use(Language language)
    {
        Words.Clear();
        Voices.Clear();
        Pictures.Clear();
        Missing.Clear();
        _isEnglish = language == Language.English;
        if (_isEnglish)
        {
            Loudness = Resources.Load<TextAsset>(EnglishLoudness);
            return;
        }

        var info = Resources.Load<LanguageInfo>(Folder + language);
        Loudness = info.Loudness;
        foreach (var voice in info.Voices)
            Voices[voice.name] = voice;
        foreach (var picture in info.Pictures)
            Pictures[picture.name] = picture;
        Read(info.Words.text);
    }

    /// <summary>The same words in the language of the player.</summary>
    public static string Of(string english)
    {
        if (_isEnglish || string.IsNullOrWhiteSpace(english))
            return english;
        if (Words.TryGetValue(Plain(english), out var words))
            return words;

        if (Application.isEditor && english.Any(char.IsLetter) && Missing.Add(english))
            Debug.LogWarning($"Not translated yet: {english}");
        return english;
    }

    /// <summary>For words with something in between, such as "{0} of {1}".</summary>
    public static string Of(string english, params object[] parts) => string.Format(Of(english), parts);

    /// <summary>The recording in the language of the player. Null when nobody has recorded it: English would not fit the words.</summary>
    public static AudioClip Of(AudioClip english) =>
        _isEnglish || english == null ? english : Voices.GetValueOrDefault(english.name);

    /// <summary>The picture with words in the language of the player. Most pictures have no words, and stay the same.</summary>
    public static Texture2D Of(Texture2D english) => english == null ? null : Pictures.GetValueOrDefault(english.name, english);

    /// <summary>All words that a screen has in its layout. Before anything else is written on it.</summary>
    public static void Translate(this VisualElement screen)
    {
        if (!_isEnglish)
            screen.Query<TextElement>().ForEach(element => element.text = Of(element.text));
    }

    private static void Read(string file)
    {
        var english = "";
        foreach (var line in file.Split('\n').Select(line => line.TrimEnd('\r')))
        {
            if (line.StartsWith(Answer))
                Words[english] = WithBreaks(line[Answer.Length..]);
            else if (line.Length > 0 && !line.StartsWith(Comment))
                english = Plain(WithBreaks(line));
        }
    }

    private static string WithBreaks(string line) => line.Replace("\\n", "\n");

    /// <summary>Where a line breaks makes no difference, and a space that keeps two words together is just a space.</summary>
    private static string Plain(string text) => string.Join(' ', text.Split((char[])null, StringSplitOptions.RemoveEmptyEntries));
}
