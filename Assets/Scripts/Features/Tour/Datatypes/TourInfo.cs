using System;
using UnityEngine;

/// <summary>A trip past planets, in the order of the story.</summary>
[CreateAssetMenu(fileName = "Tour", menuName = "Tour", order = 2)]
public class TourInfo : ScriptableObject
{
    [Tooltip("In this order. The next planet opens when the player comes back from the one before it")]
    public TourStop[] Stops = { };

    [Tooltip("In space, when it is time to go home. In the demo that is after the last stamp, and in the full game when everybody has answered")]
    public DialogItem HomeDialog;

    [Tooltip("For a player who doesn't know what to do")]
    public HelpLine[] Help = { };
}

[Serializable]
public class TourStop
{
    public PlanetInfo Planet;
    [Tooltip("What the guide tells in space before that, once. Something that they pass on the way")]
    public DialogItem[] OnTheWay = { };
    [Tooltip("What the guide says in space, when it is time to go there")]
    public DialogItem CallDialog;
    [Tooltip("What the guide says when the player can't find it. Empty when the arrow is enough")]
    public DialogItem FindDialog;
    [Tooltip("Only in the demo: on the planet, when there is nothing left to do. At most twelve words, or they don't fit on the screen of the guide")]
    public DialogItem LeaveDialog;
}
