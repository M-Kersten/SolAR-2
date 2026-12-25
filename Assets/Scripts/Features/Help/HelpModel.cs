using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>What the guide shows to a player who doesn't know what to do.</summary>
public class HelpModel : MonoBehaviour
{
    private readonly List<HelpSpot> _spots = new();

    /// <summary>What the arrow points at. Null when there is no arrow.</summary>
    public HelpTarget? Target { get; private set; }

    internal void Add(HelpSpot spot) => _spots.Add(spot);

    internal void Remove(HelpSpot spot) => _spots.Remove(spot);

    /// <summary>What the player can use now for this step.</summary>
    public HelpTarget[] TargetsFor(HelpStep step)
    {
        return _spots.Where(spot => spot.Step == step).Select(spot => spot.Target).Where(target => target.CanBeUsed).ToArray();
    }

    internal void PointAt(HelpTarget? target) => Target = target;
}
