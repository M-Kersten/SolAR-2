using System.Linq;
using UnityEngine;

/// <summary>
/// A place in Gale crater. The first one is where the player lands. Along the river three stones tell what happened there,
/// and on the side there is a sight.
/// </summary>
public class CraterStop : PlaceStop
{
    [Tooltip("From left to right. Only along the river")]
    public DustyStoneView[] Stones = { };

    [Tooltip("Where Curiosity stands, with its face to the player. Empty where it never comes")]
    public Transform RoverSpot;

    [Tooltip("The nearest place in the river, for its sound")]
    public Transform Water;

    [Tooltip("How far this is along the river, in metres. Very far for a place where the player can't hear it")]
    public float Along;

    [SerializeField, Tooltip("The sharp ground, for when the player is here")]
    private GameObject _near;

    [SerializeField, Tooltip("The same ground, but light, for when they are somewhere else")]
    private GameObject _far;

    /// <summary>Nothing hides under dust any more.</summary>
    public bool IsClean => Stones.All(stone => stone.IsClean);

    /// <summary>The player knows which stone it is.</summary>
    public bool IsSolved => Stones.Any(stone => stone.IsRight && stone.IsAnswered);

    public void ShowDetails(bool isHere)
    {
        _near.SetActive(isHere);
        _far.SetActive(!isHere);
        foreach (var stone in Stones)
            stone.gameObject.SetActive(isHere);
    }
}
