using UnityEngine;

public static class Smoothing
{
    /// <summary>
    /// How far to move to a target this frame, for use in a Lerp. The movement looks the same at any frame rate; a plain
    /// "deltaTime * speed" doesn't.
    /// </summary>
    public static float Step(float speed)
    {
        return 1 - Mathf.Exp(-speed * Time.deltaTime);
    }

    /// <summary>
    /// How far something is from its place that gets a push and comes back, from 0 to 1. It starts from rest, is away soon,
    /// and takes the rest of the time to come back.
    /// </summary>
    /// <param name="time">From 0 to 1</param>
    /// <param name="rise">The part of the time in which it goes away</param>
    public static float Push(float time, float rise)
    {
        return time < rise ? Mathf.SmoothStep(0, 1, time / rise) : Mathf.SmoothStep(1, 0, (time - rise) / (1 - rise));
    }
}
