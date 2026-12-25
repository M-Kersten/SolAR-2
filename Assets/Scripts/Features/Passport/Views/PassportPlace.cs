using UnityEngine;

/// <summary>
/// Where a passport hangs open in front of the player: a bit below their eyes, and leaning back so that they can read it.
/// </summary>
public static class PassportPlace
{
    // Meta advises against panels between 50 and 80 cm, so it is a bit closer than that
    private const float Distance = .455f;
    private const float ShortestDistance = .3f;
    private const float Drop = .165f;
    private const float LeanBack = 19;
    private const float FreeRadius = .16f;

    // Where it comes from when there is no hand to come from
    private const float PocketDistance = .3f;
    private const float PocketDrop = .5f;

    /// <summary>
    /// It is closer when a planet or the robot would be in front of it, and then also smaller, so its words always look as big.
    /// </summary>
    public static (Pose Pose, float Size) InFrontOf(PlayerRig playerRig)
    {
        var ahead = (playerRig.InFront(Distance, Drop).position - playerRig.Camera.transform.position).normalized;
        var free = playerRig.FreeDistance(ahead, Distance, FreeRadius, playerRig.transform);
        var size = Mathf.Max(ShortestDistance, free) / Distance;
        var place = playerRig.InFront(Distance * size, Drop * size);
        place.rotation *= Quaternion.Euler(LeanBack, 0, 0);
        return (place, size);
    }

    public static Vector3 PocketOf(PlayerRig playerRig) => playerRig.InFront(PocketDistance, PocketDrop).position;
}
