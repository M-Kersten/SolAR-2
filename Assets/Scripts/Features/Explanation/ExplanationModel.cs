using System;
using UnityEngine;

/// <summary>What somebody explains now to a player of 13 or older.</summary>
public class ExplanationModel : MonoBehaviour
{
    public event Action OnStarted;
    /// <summary>There is a next line, so the drawing changes.</summary>
    public event Action OnNextLine;
    public event Action OnEnded;

    /// <summary>Null when nobody explains anything.</summary>
    public ExplanationInfo Current { get; private set; }
    /// <summary>Who does that. Null when it is the robot that flies along.</summary>
    public Mouth Teller { get; private set; }
    /// <summary>Who the player is with, also when the robot explains it. Null when there is nobody else.</summary>
    public Mouth Guest { get; private set; }
    /// <summary>Which line of it they say now, from 0.</summary>
    public int Line { get; private set; }

    internal void Begin(ExplanationInfo explanation, Mouth teller, Mouth guest)
    {
        Current = explanation;
        Teller = teller;
        Guest = guest;
        Line = -1;
        OnStarted?.Invoke();
    }

    internal void GoToNextLine()
    {
        Line++;
        OnNextLine?.Invoke();
    }

    internal void End()
    {
        Current = null;
        Teller = null;
        Guest = null;
        OnEnded?.Invoke();
    }
}
