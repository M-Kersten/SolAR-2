using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Which way the player leans on a surfboard: with their body, or with both arms like the wings of a plane. Either of them is enough, so it works in a chair and
/// with one arm too.
/// </summary>
public class SurfLean
{
    // In metres
    /// <summary>The head this far aside is as far as it goes.</summary>
    private const float FullLean = .16f;
    /// <summary>One hand this much higher than the other is the same.</summary>
    private const float FullTilt = .5f;
    /// <summary>Hands that are closer together than this just hang down, or reach for the ice.</summary>
    private const float WingsFrom = .85f;
    private const float WingsTo = 1.1f;
    /// <summary>Whoever steps further aside than this has moved, and stands straight again there.</summary>
    private const float FarthestLean = .24f;

    /// <summary>From 0 to 1. Nobody stands perfectly still.</summary>
    private const float Unnoticed = .14f;
    private const float ShareOfArms = .8f;

    // Per second
    private const float FollowSpeed = 5;
    /// <summary>Slowly the way the player stands becomes straight.</summary>
    private const float ForgetSpeed = .07f;

    private readonly HandGrip _left = new();
    private readonly HandGrip _right = new();

    /// <summary>From -1 to 1. Above 0 is to the side that was asked for.</summary>
    public float Value { get; private set; }
    /// <summary>Where the head of the player is when they don't lean.</summary>
    public Vector3 Middle { get; private set; }

    public void Begin(Vector3 eyes) => (Middle, Value) = (eyes, 0);

    /// <summary>For every frame.</summary>
    /// <param name="side">In the world, flat and 1 metre long</param>
    /// <param name="isBalancing">False while a hand does something else</param>
    public void Read(Vector3 eyes, Vector3 side, bool isBalancing)
    {
        var aside = Vector3.ProjectOnPlane(eyes - Middle, Vector3.up);
        Middle += (aside - Vector3.ClampMagnitude(aside, FarthestLean)) + aside * Smoothing.Step(ForgetSpeed);
        var lean = Vector3.Dot(eyes - Middle, side) / FullLean;
        if (isBalancing && _left.Read(InteractorHandedness.Left) && _right.Read(InteractorHandedness.Right))
            lean += ShareOfArms * TiltOfArms(side);

        lean = Mathf.Clamp(lean, -1, 1);
        lean = Mathf.Sign(lean) * Mathf.InverseLerp(Unnoticed, 1, Mathf.Abs(lean));
        Value = Mathf.Lerp(Value, lean, Smoothing.Step(FollowSpeed));
    }

    private float TiltOfArms(Vector3 side)
    {
        var wings = _right.Palm.position - _left.Palm.position;
        var width = Vector3.Dot(wings, side);
        // The hand on that side is the lowest one
        return -Mathf.Sign(width) * wings.y / FullTilt * Mathf.InverseLerp(WingsFrom, WingsTo, Mathf.Abs(width));
    }
}
