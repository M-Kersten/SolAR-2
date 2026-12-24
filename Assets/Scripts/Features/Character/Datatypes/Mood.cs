using System.Collections.Generic;
using UnityEngine;

/// <summary>What a character looks like in a certain mood: a goal for every part that is not at rest.</summary>
public class Mood
{
    /// <summary>With the head, and with the eyes that are in LookingEyes.</summary>
    public bool LooksAtPlayer;
    /// <summary>Null when all of its eyes look.</summary>
    public string LookingEye;
    /// <summary>From -100 for a small pupil to 100 for a wide one.</summary>
    public float Pupil;
    public float SwaySpeed;
    /// <summary>Around its own axis, in degrees per second.</summary>
    public float Spin;

    public readonly Dictionary<string, PartPose> Parts = new();

    public bool LooksWith(string eye) => LooksAtPlayer && (LookingEye == null || LookingEye == eye);
}

/// <summary>
/// In the directions of the character itself. Angles: X nods down, Y turns to its own left, Z leans to its own left. Moves in
/// metres: X to its own left, Y up, Z to the front.
/// </summary>
public struct PartPose
{
    public Vector3 Angles;
    public Vector3 Move;
    /// <summary>How far it swings around its goal, like an arm that waves.</summary>
    public Vector3 Sway;
    public Vector3 SwayMove;
}

/// <summary>One moment in a story of a character.</summary>
public readonly struct Beat
{
    public readonly string Mood;
    private readonly Vector2 _duration;

    public Beat(string mood, Vector2 duration)
    {
        Mood = mood;
        _duration = duration;
    }

    public float Duration() => Random.Range(_duration.x, _duration.y);
}
