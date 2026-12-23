using UnityEngine;

public static class TransformExtensions
{
    /// <summary>Turns a label or button to the player, and keeps it upright when the player tilts their head.</summary>
    public static void FacePlayer(this Transform target, Camera camera)
    {
        target.rotation = Quaternion.LookRotation(target.position - camera.transform.position, Vector3.up);
    }

    /// <summary>Turns a prop to the player like a panel, but upright: things that hang or stand don't lean over.</summary>
    public static void FacePlayerUpright(this Transform prop, Camera camera)
    {
        var fromPlayer = Vector3.ProjectOnPlane(prop.position - camera.transform.position, Vector3.up);
        prop.rotation = Quaternion.LookRotation(fromPlayer, Vector3.up);
    }
}
