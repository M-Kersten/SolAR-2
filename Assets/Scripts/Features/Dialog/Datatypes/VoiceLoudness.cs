using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>
/// How loud every voice is from moment to moment. That was measured beforehand, because the game can't look into a compressed sound. So
/// whoever talks can nod just before a loud word, and it also works where nobody hears the sound.
/// Docs/Characters/Voices/bake_loudness.py makes the file again after new recordings.
/// </summary>
public class VoiceLoudness
{
    private const float PerSecond = 20;

    private readonly Dictionary<string, byte[]> _curves = new();

    private TextAsset _file;

    /// <summary>Every language has its own file. Does nothing for the one that it already knows.</summary>
    public void Read(TextAsset file)
    {
        if (file == _file)
            return;

        _file = file;
        _curves.Clear();
        if (file == null)
            return;

        using var reader = new BinaryReader(new MemoryStream(file.bytes));
        for (var left = reader.ReadInt32(); left > 0; left--)
        {
            var voice = reader.ReadString();
            _curves[voice] = reader.ReadBytes(reader.ReadInt32());
        }
    }

    /// <summary>For one voice, from its start to its end. Null for a recording that is newer than the file.</summary>
    public byte[] CurveOf(AudioClip voice) => _curves.GetValueOrDefault(voice.name);

    /// <summary>From 0 to 1. Before the voice starts and after its end it is 0.</summary>
    /// <param name="time">Since the start of the voice, in seconds</param>
    public static float At(byte[] curve, float time)
    {
        var place = time * PerSecond;
        var step = Mathf.FloorToInt(place);
        return step >= 0 && step + 1 < curve.Length ? Mathf.Lerp(curve[step], curve[step + 1], place - step) / byte.MaxValue : 0;
    }
}
