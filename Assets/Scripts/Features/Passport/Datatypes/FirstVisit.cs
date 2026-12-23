using System;

/// <summary>The first spacecraft at a planet, for the line through the years on the last page.</summary>
[Serializable]
public class FirstVisit
{
    public int Year;
    public string Spacecraft;
    /// <summary>The player has to go to one of these to see which spacecraft it was. Empty when it is no secret.</summary>
    public PlanetName[] Planets = { };
}
