using System;
using UnityEngine;

/// <summary>A part of what somebody tells who has no game to play. The robot can join in.</summary>
[Serializable]
public class StoryPart
{
    [Tooltip("Only for a player who was on all of these planets. Otherwise they don't know who it is about. Empty = for everybody")]
    public PlanetName[] OnlyAfter = { };
    public StoryLine[] Lines = { };
    [Tooltip("What the player does after these lines, before the next part. Empty when they only listen")]
    public StoryGameView Game;
}

[Serializable]
public class StoryLine : GuestLine
{
    [Tooltip("The robot says this line. The mood is how the other one listens to it")]
    public bool IsFromRobot;
    [Tooltip("What the player hears first, like the beeps of Sputnik. Can be empty")]
    public AudioClip SoundBefore;
    [Tooltip("The answer to the question of the whole journey. After it the first page of the passport changes")]
    public bool IsAnswer;
    [Tooltip("Who says this line, when there are two of them. Empty for the one that the player meets")]
    public Mouth Speaker;
}
