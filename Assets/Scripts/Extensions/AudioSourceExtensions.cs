using UnityEngine;

public static class AudioSourceExtensions
{
    /// <summary>
    /// Many recordings start with something quiet, and the thud comes later. This skips that, so the player hears it when they
    /// see it.
    /// </summary>
    /// <param name="skipped">In seconds of the recording. Its pitch doesn't matter</param>
    public static void PlayFrom(this AudioSource source, float skipped)
    {
        source.Play();
        source.time = skipped;
    }
}
