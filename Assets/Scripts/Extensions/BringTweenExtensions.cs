using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// For large things that stand on the floor or on the ground, like the table with the radio: the robot takes them out of its backpack
/// and puts them down with a thud. Like that nothing grows out of nothing, and everything has weight.
/// </summary>
public static class BringTweenExtensions
{
    /// <summary>In seconds, from the backpack of the robot to right above its place.</summary>
    public const float FlightDuration = .55f;
    private const float FlightHeight = .16f;
    /// <summary>Things are smaller in the backpack of the robot, or they would stick out of it. The same as for what it holds</summary>
    private const float PackedSize = .22f;
    /// <summary>It is out of the backpack after this part of the flight, and as large as it is.</summary>
    private const float UnpackedAfter = .4f;

    // Then it is set down. The clip of a box that comes out clicks when it hits the floor, .28 seconds after its start
    private const float DropHeight = .22f;
    private const float DropDuration = .28f;
    private const float HopHeight = .014f;
    private const float HopDuration = .13f;

    /// <summary>It flies over in an arc, hangs still above its place, is set down, and hops once.</summary>
    /// <param name="place">Where it stands, from its parent</param>
    /// <param name="robot">Its backpack is asked for in every frame, because the robot moves</param>
    public static Tween DOBring(this Transform prop, Vector3 place, BotModel robot)
    {
        const float Duration = FlightDuration + DropDuration + HopDuration;
        var above = place + Vector3.up * DropHeight;
        prop.DOKill();
        return DOVirtual.Float(0, Duration, Duration, time =>
        {
            if (time < FlightDuration)
            {
                Fly(prop, robot, above, time / FlightDuration);
                return;
            }

            var dropped = Mathf.Min(1, (time - FlightDuration) / DropDuration);
            var hop = Mathf.Max(0, time - FlightDuration - DropDuration) / HopDuration;
            prop.localPosition = Vector3.Lerp(above, place, dropped * dropped) + Vector3.up * (HopHeight * 4 * hop * (1 - hop));
            prop.localScale = Vector3.one;
        }).SetEase(Ease.Linear).SetTarget(prop).SetLink(prop.gameObject).OnStart(() => Draw(prop, true));
    }

    /// <summary>The robot puts it back in its backpack, and from then on it isn't there.</summary>
    public static void DOTakeAway(this Transform prop, BotModel robot)
    {
        prop.DOKill();
        if (prop.localScale == Vector3.zero)
            return;

        var place = prop.localPosition;
        DOVirtual.Float(1, 0, FlightDuration, passed => Fly(prop, robot, place, passed))
            .SetEase(Ease.Linear).SetTarget(prop).SetLink(prop.gameObject).OnComplete(prop.Hide);
    }

    /// <summary>
    /// A prop of size zero still costs the headset all its triangles, so it isn't drawn either. Its renderers stay switched on, because
    /// some props switch those themselves, and its scripts go on.
    /// </summary>
    public static void Hide(this Transform prop)
    {
        prop.localScale = Vector3.zero;
        Draw(prop, false);
    }

    private static void Draw(Transform prop, bool isDrawn)
    {
        foreach (var part in prop.GetComponentsInChildren<Renderer>(true))
            part.forceRenderingOff = !isDrawn;
    }

    /// <param name="passed">0 is in the backpack, 1 is where it goes</param>
    private static void Fly(Transform prop, BotModel robot, Vector3 goal, float passed)
    {
        var backpack = robot.Backpack != null ? prop.parent.InverseTransformPoint(robot.Backpack.position) : goal;
        var way = PropTweenExtensions.Carry(passed);
        prop.localPosition = Vector3.Lerp(backpack, goal, way) + Vector3.up * (FlightHeight * 4 * way * (1 - way));
        prop.localScale = Vector3.one * Mathf.SmoothStep(PackedSize, 1, passed / UnpackedAfter);
    }
}
