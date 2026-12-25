using System;
using UnityEngine;

/// <summary>Something that the one that the player meets on a planet tells after the game.</summary>
[Serializable]
public class GuestStory
{
    public GuestLine[] Lines = { };
}

[Serializable]
public class GuestLine
{
    [Tooltip("Name of the line in the settings of the game")]
    public string Line;
    [Tooltip("From the text file of the character")]
    public string Mood;
}
