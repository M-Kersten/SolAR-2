using System;
using System.Linq;
using UnityEngine;

/// <summary>What the robot answers when the player points at it.</summary>
[CreateAssetMenu(fileName = "Guide", menuName = "Guide", order = 3)]
public class GuideInfo : ScriptableObject
{
    [Tooltip("On a planet, while the robot points at what comes next. After that it asks if the player wants to go there")]
    public DialogItem WayDialog;
    [Tooltip("On a planet, when the player first has to do something here")]
    public DialogItem LookAroundDialog;
    [Tooltip("On a planet, when the player can fly on")]
    public DialogItem FlyOnDialog;
    [Tooltip("The same, when the player has also seen every place on the side")]
    public DialogItem LeaveDialog;
    [Tooltip("On a planet, for a player who doesn't want to fly on yet")]
    public DialogItem MoreDialog;
    [Tooltip("In space, when the player has been on every planet")]
    public DialogItem AllVisitedDialog;

    [Tooltip("In space, when the player asks again. One after the other")]
    public GuideChat[] InSpace = { };
    [Tooltip("On a planet, when the player asks again. One after the other. At most twelve words")]
    public PlanetChats[] OnPlanets = { };

    public DialogItem[] ChatsOn(PlanetInfo planet)
    {
        return OnPlanets.Where(chats => chats.Planet == planet).SelectMany(chats => chats.Dialogs).ToArray();
    }
}

[Serializable]
public class GuideChat
{
    [Tooltip("Usually one. More when they belong together: then every next tap tells the next one")]
    public DialogItem[] Dialogs = { };
    [Tooltip("Only for a player who has been there. Can be empty")]
    public PlanetInfo After;
}

[Serializable]
public class PlanetChats
{
    public PlanetInfo Planet;
    public DialogItem[] Dialogs = { };
}
