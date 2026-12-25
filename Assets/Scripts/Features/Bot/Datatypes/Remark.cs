using System;
using UnityEngine;

/// <summary>What the robot thinks of the place where they are, or what the place does to it. It says that by itself.</summary>
[Serializable]
public class Remark
{
    public DialogItem Dialog;
    [Tooltip("The robot holds out its hand, because it wants to look around together. When nobody takes it, it goes on after a while")]
    public bool AsksForHand;
    [Tooltip("In seconds: after this nobody says anything, so the player can look around. 0 for the usual pause")]
    public float QuietAfter;
}
