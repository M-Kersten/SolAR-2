using System;
using System.Linq;
using UnityEngine;

[CreateAssetMenu(fileName = "Dialog", menuName = "Dialog", order = 0)]
public class DialogItem: ScriptableObject
{
    private const float SecondsToRead = 1.5f;
    private const float SecondsPerCharacter = .08f;
    private const float PauseAfterVoice = .7f;

    [TextArea]
    public string Text;
    public BotAnimation Animation;
    [Tooltip("The voice. Empty when this line has not been recorded")]
    public AudioClip Sound;
    public float CustomDuration;
    public bool EndlessDuration;
    [Tooltip("Only for a line with [Planet] in it: a voice for each planet. Filled by Docs/Characters/Voices/to_unity.py")]
    public PlanetVoice[] PlanetVoices = { };

    /// <summary>Time to read it, and to hear it when there is a voice.</summary>
    public float Duration => Mathf.Max(SecondsToRead + Text.Length * SecondsPerCharacter, VoiceDuration);

    /// <summary>Only the time to hear it. 0 without a voice.</summary>
    public float VoiceDuration => Sound != null ? Sound.length + PauseAfterVoice : 0;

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
