using UnityEngine;

/// <summary>
/// What the player sees of a voice: a nod that comes a moment before a loud word, and eyes that move with every syllable. It follows the
/// recording itself, so it stops in the silences.
/// </summary>
public class RobotVoice
{
    /// <summary>Whoever talks moves first and makes the sound after that. In seconds</summary>
    private const float NodAhead = .12f;
    /// <summary>In degrees, for a word that is as loud as it gets after a silence.</summary>
    private const float Nod = 11;
    private const float MostNod = 5;
    private const float NodSpeed = 9;
    /// <summary>How fast it gets used to a loud voice.</summary>
    private const float EarSpeed = 2;

    private readonly DialogModel _dialogModel;
    private float _usual;
    private float _nod;

    public RobotVoice(DialogModel dialogModel) => _dialogModel = dialogModel;

    /// <summary>For every frame.</summary>
    /// <returns>How far the head goes down, in degrees</returns>
    public float Move(bool isTalking)
    {
        var loud = isTalking ? _dialogModel.Loudness(NodAhead) : 0;
        _usual = Mathf.Lerp(_usual, loud, Smoothing.Step(EarSpeed));
        _nod = Mathf.Lerp(_nod, Mathf.Clamp((loud - _usual) * Nod, -MostNod, MostNod), Smoothing.Step(NodSpeed));
        return _nod;
    }
}
