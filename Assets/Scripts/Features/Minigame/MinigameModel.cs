using System;
using UnityEngine;

/// <summary>
/// The game that the player plays on a planet. They stay on the surface, and a game can go on while they travel to another
/// landmark. It has no clock and no score.
/// </summary>
public class MinigameModel : MonoBehaviour
{
    public event Action OnStarted;
    public event Action OnEnded;
    /// <summary>The robot says something about a game, also when the player doesn't play it yet.</summary>
    public event Action<MinigameInfo, string> OnToldLine;
    /// <summary>The robot wants a stamp in its own passport.</summary>
    public event Action OnStampAsked;

    /// <summary>Null when the player doesn't play.</summary>
    public MinigameInfo Current { get; private set; }
    /// <summary>What the robot said last about this game. Null when it said nothing yet.</summary>
    public string LastLine { get; private set; }
    public bool IsStampAsked { get; private set; }
    /// <summary>The robot is in the middle of the story that belongs to the game.</summary>
    public bool IsTellingStory { get; private set; }
    /// <summary>
    /// Who the player meets here has answered the question of the story. So they can fly on, and nothing on this planet has to
    /// be done any more.
    /// </summary>
    public bool IsComplete { get; private set; }
    /// <summary>Also during a story, because the robot can't tell one and ask to travel at the same time.</summary>
    public bool HidesLandmarks => Current != null && (Current.HidesLandmarks || IsTellingStory);

    internal void Begin(MinigameInfo game)
    {
        Current = game;
        LastLine = null;
        OnStarted?.Invoke();
    }

    internal void Tell(MinigameInfo game, string line)
    {
        if (Current == game)
            LastLine = line;
        OnToldLine?.Invoke(game, line);
    }

    /// <summary>Somebody else is busy or talking, and what the robot said before that isn't true anymore.</summary>
    internal void ForgetLine() => LastLine = null;

    internal void StartStory() => IsTellingStory = true;

    internal void Complete() => IsComplete = true;

    /// <summary>At the end, or in the middle of it.</summary>
    internal void LeaveStory()
    {
        IsTellingStory = false;
        IsStampAsked = false;
    }

    internal void AskForStamp()
    {
        IsStampAsked = true;
        OnStampAsked?.Invoke();
    }

    internal void ReceiveStamp() => IsStampAsked = false;

    internal void End()
    {
        if (Current == null)
            return;

        Current = null;
        LeaveStory();
        OnEnded?.Invoke();
    }

    /// <summary>The next time that the player lands, everything can be done again.</summary>
    internal void LeavePlanet()
    {
        End();
        IsComplete = false;
    }
}
