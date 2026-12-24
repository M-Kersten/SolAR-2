using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;

/// <summary>Movements that several props share. Keep the tween and kill it before the next one: only one can move a prop.</summary>
public static class PropTweenExtensions
{
    private const float SwaySpeed = 13;
    private const float FlightHeight = .07f;

    /// <summary>Something that hangs gives way and settles.</summary>
    public static Tween DOSway(this Transform hanging, float degrees, float duration)
    {
        // It can still be swaying from the last time
        float? start = null;
        return DOVirtual.Float(0, 1, duration, time =>
        {
            start ??= Mathf.DeltaAngle(0, hanging.localEulerAngles.x);
            var rest = (1 - time) * (1 - time);
            var angle = (start.Value * (1 - time) + degrees * Mathf.Sin(time * SwaySpeed)) * rest;
            hanging.localRotation = Quaternion.AngleAxis(angle, Vector3.right);
        }).SetEase(Ease.Linear).SetLink(hanging.gameObject);
    }

    /// <summary>The robot flies with a prop from where it is now to a place, in a low arc.</summary>
    public static Tween DOFly(this Transform prop, Pose end, float duration)
    {
        Pose? start = null;
        return DOVirtual.Float(0, 1, duration, time =>
        {
            // Now, and not when this tween was made: it can be a part of a longer movement
            start ??= prop.GetWorldPose();
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(time * Mathf.PI));
            prop.SetPositionAndRotation(
                Vector3.Lerp(start.Value.position, end.position, time) + arc,
                Quaternion.Slerp(start.Value.rotation, end.rotation, time));
        }).SetEase(Ease.InOutQuad).SetLink(prop.gameObject);
    }
}
