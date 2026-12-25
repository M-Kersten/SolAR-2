using System;
using UnityEngine;

/// <summary>Somebody who lives at a planet, and what they answer to the question of the story.</summary>
[Serializable]
public class PassportFriend
{
    public PlanetInfo Planet;
    public string Name;
    [Tooltip("As short as possible, because it is one line on the page")]
    public string Answer;
    public Texture2D Portrait;

    [Header("The planet")]
    [Tooltip("As long as nobody there has answered")]
    public Texture2D Outline;
    [Tooltip("Filled in, after the answer")]
    public Texture2D Ink;
    [Tooltip("Larger than 1 for a planet with rings in the picture, or the planet itself looks too small")]
    public float Size = 1;
}
