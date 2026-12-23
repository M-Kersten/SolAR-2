using UnityEngine;

public static class TransformExtensions
{
    /// <summary>Turns a label or button to the player, and keeps it upright when the player tilts their head.</summary>
    public static void FacePlayer(this Transform target, Camera camera)
    {
        target.rotation = Quaternion.LookRotation(target.position - camera.transform.position, Vector3.up);
    }
}
