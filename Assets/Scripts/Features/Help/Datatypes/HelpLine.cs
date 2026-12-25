using System;
using UnityEngine;

/// <summary>How the guide helps with one step, when the player doesn't know what to do. All times are in seconds of silence.</summary>
[Serializable]
public class HelpLine
{
    public HelpStep Step;

    [Tooltip("Until an arrow points at it")]
    public float ArrowDelay = 10;

    [Tooltip("What the guide says. Empty when the arrow is enough")]
    public DialogItem Dialog;

    [Tooltip("For a player without controllers. Empty when it is the same")]
    public DialogItem DialogForHands;

    [Tooltip("Until the guide says it")]
    public float DialogDelay = 15;

    [Tooltip("Until the guide says it again")]
    public float RepeatDelay = 25;
}
