using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;

/// <summary>Movements that several props share. Keep the tween and kill it before the next one: only one can move a prop.</summary>
public static class PropTweenExtensions
{
    private const float SwaySpeed = 13;
    private const float FlightHeight = .07f;
    /// <summary>It hangs in a hand, so it stays behind and then swings through. In degrees, for a flight of a metre</summary>
    public const float FlightSwing = 9;
    /// <summary>For a prop with parts that hang and swing by themselves (see Swing). Together that is enough</summary>
    public const float LittleSwing = 3;
    private const float MostSwing = 12;
    /// <summary>Around the player, in degrees per second. A longer way takes longer</summary>
    private const float TurnSpeed = 125;
    private const float CalmTurnSpeed = 45;
    /// <summary>Things are smaller in the backpack of the robot, or they would stick out of it</summary>
    private const float PackedSize = .22f;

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

    /// <summary>
    /// The robot flies with a prop from where it is now to a place, in a low arc. From one side of the player to the other
    /// it flies around them, and not close past their face.
    /// </summary>
    /// <param name="eyes">Of the player</param>
    /// <param name="duration">In seconds. From the other side of the player it takes a bit longer</param>
    /// <param name="swingPerMetre">How far it stays behind, in degrees for a flight of a metre</param>
    public static Tween DOFly(this Transform prop, Pose end, Vector3 eyes, float duration, float swingPerMetre = FlightSwing)
    {
        return Fly(prop, end, eyes, duration, swingPerMetre, TurnSpeed, FlightHeight).SetEaseCarry();
    }

    /// <summary>
    /// The same for something large that often has to come from the other side of the player. It is close to them all the way,
    /// so it takes its time and never goes much faster than it does on average.
    /// </summary>
    /// <param name="dip">How far it goes down on its way, in metres, to pass below what the player looks at. With 0 it goes up a bit</param>
    public static Tween DOFlyCalmly(this Transform prop, Pose end, Vector3 eyes, float duration, float swingPerMetre, float dip)
    {
        return Fly(prop, end, eyes, duration, swingPerMetre, CalmTurnSpeed, dip > 0 ? -dip : FlightHeight).SetEase(Ease.InOutSine);
    }

    private static Tween Fly(
        Transform prop, Pose end, Vector3 eyes, float duration, float swingPerMetre, float turnSpeed, float height)
    {
        Pose? start = null;
        duration = Mathf.Max(duration, Mathf.Abs(TurnBetween(prop.position - eyes, end.position - eyes)) / turnSpeed);
        return DOVirtual.Float(0, 1, duration, time =>
        {
            // Now, and not when this tween was made: it can be a part of a longer movement
            start ??= prop.GetWorldPose();
            var arc = Vector3.up * (height * Mathf.Sin(time * Mathf.PI));
            var way = Vector3.ProjectOnPlane(end.position - start.Value.position, Vector3.up);
            var swing = Mathf.Min(swingPerMetre * way.magnitude, MostSwing) * Mathf.Sin(time * 2 * Mathf.PI);
            var place = eyes + Around(start.Value.position - eyes, end.position - eyes, time) + arc;
            var rotation = Quaternion.Slerp(start.Value.rotation, end.rotation, time);
            prop.SetPositionAndRotation(place, Quaternion.AngleAxis(swing, Vector3.Cross(Vector3.up, way)) * rotation);
        }).SetLink(prop.gameObject);
    }

    /// <summary>It is in the backpack of the robot, and small. DOFly and DOUnpack take it out.</summary>
    public static void PutIn(this Transform prop, Transform backpack, Quaternion rotation)
    {
        prop.SetPositionAndRotation(backpack.position, rotation);
        prop.localScale = Vector3.one * PackedSize;
    }

    /// <summary>It gets its real size as soon as it is out of the backpack, in the first part of its flight.</summary>
    public static Tween DOUnpack(this Transform prop, float flightDuration, float size = 1)
    {
        return prop.DOScale(size, flightDuration * .4f).SetEase(Ease.InOutSine);
    }

    /// <summary>
    /// It goes from where it hangs into the backpack, that can fly away meanwhile. Switch it off after this. The robot has to
    /// let go of it first, or it would fly after its own backpack.
    /// </summary>
    public static Tween DOPack(this Transform prop, Transform backpack, float duration)
    {
        (Pose Pose, float Size)? start = null;
        return DOVirtual.Float(0, 1, duration, time =>
        {
            start ??= (prop.GetWorldPose(), prop.localScale.x);
            var (pose, size) = start.Value;
            prop.position = Vector3.Lerp(pose.position, backpack.position, Carry(time)) + Vector3.up * (FlightHeight * Mathf.Sin(time * Mathf.PI));
            prop.localScale = Vector3.one * (size * Mathf.Lerp(1, PackedSize, time * time));
        }).SetEase(Ease.Linear).SetLink(prop.gameObject);
    }

    /// <summary>
    /// How far somebody who carries something is, both from 0 to 1. It leaves with purpose and arrives with care: 90% of the way is done
    /// after two thirds of the time, and at both ends it hangs still without a jerk.
    /// </summary>
    public static float Carry(float time) => CarryCurve(Mathf.Clamp01(time));

    /// <summary>The same movement as an ease, for tweens of others.</summary>
    public static T SetEaseCarry<T>(this T tween) where T : Tween => tween.SetEase((time, length, _, _) => Carry(time / length));

    private static float CarryCurve(float time)
    {
        return time * time * time * (20 - 45 * time + 36 * time * time - 10 * time * time * time);
    }

    /// <summary>Like Lerp, but it turns around the origin, and never comes closer to that than its start or its end.</summary>
    private static Vector3 Around(Vector3 start, Vector3 end, float time)
    {
        var from = Vector3.ProjectOnPlane(start, Vector3.up);
        var to = Vector3.ProjectOnPlane(end, Vector3.up);
        var direction = Quaternion.AngleAxis(TurnBetween(start, end) * time, Vector3.up) * from.normalized;
        return direction * Mathf.Lerp(from.magnitude, to.magnitude, time) + Vector3.up * Mathf.Lerp(start.y, end.y, time);
    }

    /// <summary>In degrees, seen from above. To the right is more than 0.</summary>
    public static float TurnBetween(Vector3 from, Vector3 to)
    {
        return Vector3.SignedAngle(Vector3.ProjectOnPlane(from, Vector3.up), Vector3.ProjectOnPlane(to, Vector3.up), Vector3.up);
    }
}
