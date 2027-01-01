using System;
using System.Collections.Generic;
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
    /// <summary>The robot goes to another place, and it doesn't wait until it has something to say.</summary>
    public event Action OnRobotMoved;
    /// <summary>There is other music from now on.</summary>
    public event Action OnMusicChanged;

    /// <summary>Null when the player doesn't play.</summary>
    public MinigameInfo Current { get; private set; }
    /// <summary>
    /// What the robot says when the player asks what to do. That is what it said last about this game, and null when it said
    /// nothing yet.
    /// </summary>
    public string LastLine { get; private set; }
    public bool IsStampAsked { get; private set; }
    /// <summary>The robot is in the middle of the story that belongs to the game.</summary>
    public bool IsTellingStory { get; private set; }
    /// <summary>
    /// Who the player meets here has answered the question of the story. So they can fly on, and nothing on this planet has to
    /// be done any more.
    /// </summary>
    public bool IsComplete { get; private set; }
    /// <summary>
    /// Where the robot stays during the game, in degrees to the right of the place itself. 0 when it can stay where it is.
    /// </summary>
    public float RobotAngle { get; private set; }
    /// <summary>What the player hears instead of the music of the planet, until they leave it. Most of the time null.</summary>
    public AudioClip Music { get; private set; }
    /// <summary>From 0 to 1: what is left of the music during the game.</summary>
    public float MusicVolume { get; private set; } = 1;
    /// <summary>It gets scary where the player is, so there is no music.</summary>
    public bool IsMusicHushed => _musicHushers.Count > 0;
    /// <summary>Also during a story, because the robot can't tell one and ask to travel at the same time.</summary>
    public bool HidesLandmarks => Current != null && (Current.HidesLandmarks || IsTellingStory);

    /// <summary>Who wants the music to hold its breath now.</summary>
    private readonly HashSet<object> _musicHushers = new();

    internal void Begin(MinigameInfo game)
    {
        Current = game;
        RobotAngle = game.RobotAngle;
        MusicVolume = game.MusicVolume;
        LastLine = null;
        OnStarted?.Invoke();
    }

    internal void Tell(MinigameInfo game, string line)
    {
        if (Current == game)
            LastLine = line;
        OnToldLine?.Invoke(game, line);
    }

    /// <summary>What the robot said last is not what the player has to do now.</summary>
    internal void RememberLine(string line) => LastLine = line;

    /// <summary>Somebody else is busy or talking, and what the robot said before that isn't true anymore.</summary>
    internal void ForgetLine() => LastLine = null;

    internal void PlaceRobot(float angle) => RobotAngle = angle;

    internal void MoveRobot(float angle)
    {
        RobotAngle = angle;
        OnRobotMoved?.Invoke();
    }

    internal void PlayMusic(AudioClip music, float volume)
    {
        Music = music;
        MusicVolume = volume;
        OnMusicChanged?.Invoke();
    }

    internal void HushMusic(object by, bool isHushed)
    {
        if (isHushed)
            _musicHushers.Add(by);
        else
            _musicHushers.Remove(by);
    }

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
        MusicVolume = 1;
        LeaveStory();
        OnEnded?.Invoke();
    }

    /// <summary>The next time that the player lands, everything can be done again.</summary>
    internal void LeavePlanet()
    {
        End();
        IsComplete = false;
        Music = null;
        _musicHushers.Clear();
    }
}
