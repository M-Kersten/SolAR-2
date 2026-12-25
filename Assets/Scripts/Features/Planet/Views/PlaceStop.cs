using UnityEngine;

/// <summary>A place on a planet where the player can stand. Its forward direction is where there is something to see.</summary>
public abstract class PlaceStop : MonoBehaviour
{
    [Tooltip("The first part of the names of its lines, in the settings of the game")]
    public string Name;

    [Tooltip("The place itself, as something to travel to. Empty where the player only lands, and never comes back")]
    public LandmarkView Landmark;
}
