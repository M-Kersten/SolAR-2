using UnityEngine;

/// <summary>Something that the arrow can point at. The arrow is next to it, on one side as the player sees it.</summary>
public readonly struct HelpTarget
{
    private readonly Collider _collider;

    public HelpTarget(Collider collider, Vector2 side)
    {
        _collider = collider;
        Side = side;
    }

    /// <summary>
    /// From the target to the arrow: X to the right and Y up. With a length of 1 the arrow is at the edge, and with less it
    /// is over the target.
    /// </summary>
    public Vector2 Side { get; }

    /// <summary>Everything in the game that the player can't use now has its collider off.</summary>
    public bool CanBeUsed => _collider != null && _collider.enabled && _collider.gameObject.activeInHierarchy;

    public Bounds Bounds => _collider.bounds;
}
