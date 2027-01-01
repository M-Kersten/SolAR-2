using System;
using System.Linq;
using UnityEngine;

[CreateAssetMenu(fileName = "Dialog", menuName = "Dialog", order = 0)]
public class DialogItem: ScriptableObject
{
    /// <summary>
    /// After a voice, in seconds, before somebody says the next line. The recordings themselves are silent for another .4
    /// seconds at the end, so the player hears a silence of 1.2 seconds.
    /// </summary>
    public const float Silence = .8f;

    private const float SecondsToRead = 1.5f;
    private const float SecondsPerCharacter = .08f;

    [TextArea, Tooltip("In English")]
    public string Text;
    public BotAnimation Animation;
    [Tooltip("The voice, in English. Empty when this line has not been recorded")]
    public AudioClip Sound;
    public float CustomDuration;
    public bool EndlessDuration;
    [Tooltip("What somebody of 13 or older hears right after this. Can be empty")]
    public ExplanationInfo More;
    [Tooltip("Only for a line with [Planet] in it: a voice for each planet. Filled by Docs/Characters/Voices/to_unity.py")]
    public PlanetVoice[] PlanetVoices = { };

    /// <summary>In the language of the player.</summary>
    public string Words => Translation.Of(Text);

    /// <summary>In the language of the player. Null when this line has not been recorded in it.</summary>
    public AudioClip Voice => Translation.Of(Sound);

    /// <summary>Until somebody can say the next line: when it is heard, or read when it has no voice, and a silence after it.</summary>
    public float Duration => (Voice != null ? VoiceDuration : TimeToRead) + Silence;

    /// <summary>
    /// How long the words stay when nobody says something new. That is longer than a voice needs for them, for a player who
    /// reads along.
    /// </summary>
    public float ShowDuration => Mathf.Max(TimeToRead, Duration);

    /// <summary>0 without a voice.</summary>
    public float VoiceDuration => Voice != null ? Voice.length : 0;

    private float TimeToRead => SecondsToRead + Words.Length * SecondsPerCharacter;

    /// <summary>The same line with the names of planets in it, and the voice that belongs to those.</summary>
    /// <param name="next">The planet that comes first. The same planet when the line doesn't have [Next] in it</param>
    public DialogItem About(PlanetName planet, PlanetName next)
    {
        var dialog = Instantiate(this);
        dialog.Text = Text.Replace("[Planet]", planet.ToString()).Replace("[Next]", next.ToString());
        dialog.Sound = PlanetVoices.FirstOrDefault(voice => voice.Planet == planet && voice.Next == next)?.Sound;
        return dialog;
    }
}

[Serializable]
public class PlanetVoice
{
    public PlanetName Planet;
    [Tooltip("The planet that comes first. The same planet when the line doesn't have [Next] in it")]
    public PlanetName Next;
    public AudioClip Sound;
}
