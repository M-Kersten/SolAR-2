using System;
using System.Linq;
using UnityEngine;

/// <summary>A page of the passport, with the stamp for a trip and the one thing to remember about it.</summary>
[Serializable]
public class PassportTrip
{
    public string Title;
    [Tooltip("One of these is enough for the stamp. Empty when the game doesn't have this trip yet")]
    public PlanetInfo[] Planets = { };
    public Texture2D Stamp;
    [Tooltip("In degrees. Nobody puts a stamp down straight")]
    public float StampAngle;
    [TextArea, Tooltip("At most three short lines")]
    public string Learned;

    public bool CanBeMade => Planets.Any(planet => planet.CanLand);
}
