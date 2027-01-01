using System;
using UnityEngine;

public class DialogModel : MonoBehaviour
{
    public DialogItem GreetDialog;
    public DialogItem ExplainPlacementDialog;
    public DialogItem VisitDialog;
    [Tooltip("For a planet that isn't open yet")]
    public DialogItem LaterDialog;
    public DialogItem WellDoneDialog;
    public DialogItem MenuDialog;
    [Tooltip("When the player says that they are up to 12 years old")]
    public DialogItem KidsDialog;
    [Tooltip("When they are older")]
    public DialogItem TeensDialog;

    public event Action<DialogItem> OnTalk;
    /// <summary>What somebody was saying doesn't matter any more.</summary>
    public event Action OnFellSilent;

    private readonly VoiceLoudness _loudness = new();
    /// <summary>What can be heard now. Null for a line without a voice, and when it was cut off.</summary>
    private AudioClip _voice;
    private byte[] _curve;
    private float _startOfVoice;

    /// <summary>Who says it, or null when it is the robot that flies along.</summary>
    public Mouth Speaker { get; private set; }

    /// <summary>Somebody's voice can be heard now. Never for a line without a voice.</summary>
    public bool IsVoiceHeard => _voice != null && Time.time < _startOfVoice + _voice.length;

    /// <summary>What the guide says to somebody who just told how old they are.</summary>
    public DialogItem ReplyTo(Audience audience) => audience == Audience.Teens ? TeensDialog : KidsDialog;

    /// <summary>Nobody has measured a recording that is newer than the file with the loudness.</summary>
    public bool HasLoudness => _curve != null;

    /// <summary>How loud the voice is, from 0 to 1. Also when the player has switched off the sound.</summary>
    /// <param name="ahead">In seconds from now. Somebody already nods a moment before the loud word</param>
    public float Loudness(float ahead = 0) => _voice != null && _curve != null ? VoiceLoudness.At(_curve, Time.time - _startOfVoice + ahead) : 0;

    internal void StartTalking(DialogItem dialog, Mouth speaker)
    {
        _loudness.Read(Translation.Loudness);
        _voice = dialog.Voice;
        _curve = _voice != null ? _loudness.CurveOf(_voice) : null;
        if (Application.isEditor && _voice != null && !HasLoudness)
            Debug.LogWarning($"Run bake_loudness.py: {_voice.name} is a new recording, and nobody can move along with it yet", _voice);
        _startOfVoice = Time.time;
        Speaker = speaker;
        OnTalk?.Invoke(dialog);
    }

    internal void FallSilent()
    {
        _voice = null;
        OnFellSilent?.Invoke();
    }
}
