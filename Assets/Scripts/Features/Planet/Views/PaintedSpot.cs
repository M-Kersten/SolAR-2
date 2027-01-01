using UnityEngine;

/// <summary>A place in a painted landscape, with its own painting all around the player and everything that belongs to it.</summary>
public class PaintedSpot : PlaceStop
{
    [Tooltip("The shapes with the painting on them. Their origin is the point that it was painted from")]
    public Transform Painting;

    [Tooltip("The part of the painting that is too far away to need a shape")]
    public Material Sky;

    [Tooltip("How high the eyes of the painter were above the painted ground, in metres. 0 when there is no ground")]
    public float PainterHeight;

    [Tooltip("From all sides, measured in the painting. For everybody who is here")]
    public PlaceLight LightAround;

    /// <summary>Everything that the player can travel to from here, and the place itself.</summary>
    public LandmarkView[] Landmarks => GetComponentsInChildren<LandmarkView>(true);
}
