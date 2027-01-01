using System.Collections.Generic;
using UnityEngine;

/// <summary>Says what there is around the robot in this place. Without one that is ordinary air.</summary>
public class SurroundingsView : MonoBehaviour
{
    // The next place may already be there when the last one goes
    private static readonly List<SurroundingsView> Everything = new();

    [SerializeField]
    private Surroundings _surroundings;

    public static Surroundings Current => Everything.Count > 0 ? Everything[^1]._surroundings : Surroundings.Air;

    private void OnEnable() => Everything.Add(this);

    private void OnDisable() => Everything.Remove(this);
}
