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
}
