using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The line around a hand, as if somebody drew around it with a pencil. The hand lies flat, and it is made of bones that are
/// round at both ends. The shader of the golden record draws one line around all of them, so it fits every hand, also one that
/// makes a peace sign.
/// </summary>
public class HandOutline
{
    /// <summary>The shader needs the same number.</summary>
    public const int MostBones = 23;

    private const int Fingers = 5;
    private const int JointsPerFinger = 4;
    private const int Index = 1 + JointsPerFinger;
    private const int Middle = Index + JointsPerFinger;
    private const int Ring = Middle + JointsPerFinger;
    private const int Little = Ring + JointsPerFinger;
    private static readonly int[] Knuckles = { Index, Middle, Ring, Little };

    // Half of how wide the line is, in metres. The hand of the robot is small, so it gets a thinner one
    private const float LineWidth = .0008f;
    private const float RobotLineWidth = .0005f;

    /// <summary>Of the hand below, from the wrist to the middle of the knuckles.</summary>
    private const float PalmLength = 10.55f;

    /// <summary>An open right hand that the player sees from its back. In the order of <see cref="HandJoints"/>.</summary>
    private static readonly Vector2[] OpenHand =
    {
        new(0, -7.6f),
        new(-2, -5.4f), new(-4.7f, -2.2f), new(-6.7f, .6f), new(-8.1f, 2.9f),
        new(-2.9f, 3.2f), new(-3.8f, 7), new(-4.4f, 9.3f), new(-4.9f, 11.1f),
        new(-.6f, 3.7f), new(-.8f, 8.1f), new(-.9f, 10.8f), new(-1, 12.8f),
        new(1.5f, 3.1f), new(2.2f, 7.2f), new(2.7f, 9.7f), new(3.1f, 11.6f),
        new(3.4f, 1.8f), new(4.9f, 4.7f), new(5.8f, 6.5f), new(6.5f, 8.1f)
    };

    /// <summary>In the middle of that hand, with all fingers.</summary>
    private static readonly Vector2 OpenHandMiddle = new(-.9f, 2.7f);

    /// <summary>Half of how thick each finger is at its joints, for a hand of the same size.</summary>
    private static readonly float[] FingerWidths =
    {
        1.45f, 1.15f, 1, .8f,
        1.06f, .88f, .78f, .66f,
        1.08f, .9f, .8f, .68f,
        1.02f, .85f, .75f, .64f,
        .92f, .74f, .65f, .56f
    };

    // The hand of the robot, from its 3D model: along the arm, and to the side of its thumb
    private static readonly Vector2 RobotPalm = new(.178f, 0);
    private const float RobotWrist = .145f;
    private const float RobotKnuckles = .2f;
    private static readonly (Vector2[] Joints, float Width)[] RobotFingers =
    {
        (new Vector2[] { new(.168f, .024f), new(.18f, .04f), new(.196f, .048f), new(.212f, .049f) }, .0108f),
        (new Vector2[] { new(.198f, .0215f), new(.216f, .0235f), new(.234f, .024f), new(.25f, .0235f) }, .01f),
        (new Vector2[] { new(.2f, 0), new(.219f, 0), new(.239f, 0), new(.256f, -.0005f) }, .0104f),
        (new Vector2[] { new(.197f, -.0215f), new(.214f, -.023f), new(.23f, -.024f), new(.243f, -.024f) }, .0098f)
    };

    private readonly List<(Vector2 From, Vector2 To, float FromWidth, float ToWidth, int Finger)> _bones = new();
    private float _lineWidth;

    /// <summary>The wrist, and the direction to the knuckles. That is so long that they are at 1.</summary>
    public Vector4 Wrist { get; private set; }

    /// <summary>On the same scale: past the longest finger.</summary>
    public float End { get; private set; }

    public int Bones => _bones.Count;

    /// <summary>An open hand, for who has none that the headset can see.</summary>
    /// <param name="middle">In metres</param>
    /// <param name="length">From the wrist to the knuckles, in metres</param>
    public static void PlaceOpenHand(Vector2[] joints, Vector2 middle, float length, bool isLeft)
    {
        var mirror = new Vector2(isLeft ? -1 : 1, 1);
        for (var i = 0; i < OpenHand.Length; i++)
            joints[i] = middle + Vector2.Scale(OpenHand[i] - OpenHandMiddle, mirror) * (length / PalmLength);
    }

    /// <param name="joints">In the order of <see cref="HandJoints"/>, in metres</param>
    /// <param name="length">From the wrist to the knuckles, in metres. Not how long that looks, because the hand can lean back</param>
    public void Set(Vector2[] joints, float length)
    {
        _bones.Clear();
        var size = length / PalmLength;
        for (var finger = 0; finger < Fingers; finger++)
        {
            for (var i = finger * JointsPerFinger; i < finger * JointsPerFinger + JointsPerFinger - 1; i++)
                Add(joints[1 + i], joints[2 + i], FingerWidths[i] * size, FingerWidths[i + 1] * size, finger + 1);
        }

        var wrist = joints[0];
        var thumb = joints[1];
        foreach (var knuckle in Knuckles)
            Add(Vector2.Lerp(wrist, joints[knuckle], .18f), joints[knuckle], 2.25f * size, FingerWidths[knuckle - 1] * size);
        Add(Vector2.Lerp(wrist, thumb, .35f), thumb, 2.05f * size, FingerWidths[0] * size);
        Add(thumb, joints[Index], 1.45f * size, 1.06f * size);
        Add(joints[Index], joints[Little], 1.06f * size, .92f * size);

        var toKnuckles = MiddleOfKnuckles(joints) - wrist;
        var forward = toKnuckles.normalized * size;
        // The line has faded away before the end of the arm
        Add(wrist - forward * 3.4f, wrist + forward * 1.3f, 2.3f * size, 2.42f * size);
        Finish(wrist, toKnuckles, LineWidth);
    }

    private static Vector2 MiddleOfKnuckles(Vector2[] joints) => (joints[Index] + joints[Middle] + joints[Ring] + joints[Little]) / 4;

    /// <summary>From the wrist of a real hand to its knuckles, in metres.</summary>
    /// <param name="joints">In the order of <see cref="HandJoints"/>, in the world</param>
    public static float LengthOf(Vector3[] joints)
    {
        return Vector3.Distance(joints[0], (joints[Index] + joints[Middle] + joints[Ring] + joints[Little]) / 4);
    }

    /// <summary>A direction straight out of the palm, or out of the back of the hand.</summary>
    /// <param name="joints">In the order of <see cref="HandJoints"/>, in the world</param>
    public static Vector3 SideOf(Vector3[] joints)
    {
        return Vector3.Cross(joints[Index] - joints[0], joints[Little] - joints[0]).normalized;
    }

    /// <summary>The left hand of the robot, that lies flat on the record.</summary>
    /// <param name="palm">In metres</param>
    /// <param name="angle">Where its fingers point: in degrees, 0 is to the right and 90 is up</param>
    /// <param name="scale">Of the robot, compared with its 3D model</param>
    public void SetRobot(Vector2 palm, float angle, float scale)
    {
        _bones.Clear();
        for (var i = 0; i < RobotFingers.Length; i++)
        {
            var (joints, width) = RobotFingers[i];
            for (var j = 0; j < joints.Length - 1; j++)
                Add(Place(joints[j]), Place(joints[j + 1]), width * scale, width * scale, i + 1);
        }

        foreach (var side in new[] { -.013f, .013f })
            Add(Place(new Vector2(.16f, side)), Place(new Vector2(.197f, side)), .018f * scale, .018f * scale);
        Add(Place(new Vector2(.172f, 0)), Place(new Vector2(.186f, 0)), .029f * scale, .029f * scale);
        Add(Place(new Vector2(.11f, 0)), Place(new Vector2(.16f, 0)), .02f * scale, .02f * scale);
        var wrist = Place(new Vector2(RobotWrist, 0));
        Finish(wrist, Place(new Vector2(RobotKnuckles, 0)) - wrist, RobotLineWidth);

        // Its palm lies on the record, so for the player its thumb is below its fingers
        Vector2 Place(Vector2 onArm)
        {
            var local = (onArm - RobotPalm) * scale;
            return palm + (Vector2)(Quaternion.Euler(0, 0, angle) * new Vector2(local.x, -local.y));
        }
    }

    private void Add(Vector2 from, Vector2 to, float fromWidth, float toWidth, int finger = 0)
    {
        _bones.Add((from, to, fromWidth, toWidth, finger));
    }

    private void Finish(Vector2 wrist, Vector2 toKnuckles, float lineWidth)
    {
        _lineWidth = lineWidth;
        var direction = toKnuckles / Mathf.Max(toKnuckles.sqrMagnitude, 1e-6f);
        Wrist = new Vector4(wrist.x, wrist.y, direction.x, direction.y);
        End = float.NegativeInfinity;
        foreach (var bone in _bones)
            End = Mathf.Max(End, Vector2.Dot(bone.To - wrist, direction) + bone.ToWidth * direction.magnitude);
    }

    /// <summary>In metres between two hands. Negative when one is over the other.</summary>
    public float DistanceTo(HandOutline other)
    {
        var smallest = float.PositiveInfinity;
        foreach (var bone in _bones)
            smallest = Mathf.Min(smallest, Mathf.Min(other.DistanceTo(bone.From) - bone.FromWidth, other.DistanceTo(bone.To) - bone.ToWidth));
        return smallest;
    }

    /// <summary>In metres from the hand to a place beside it. Negative inside the hand.</summary>
    private float DistanceTo(Vector2 place)
    {
        var smallest = float.PositiveInfinity;
        foreach (var bone in _bones)
        {
            var along = bone.To - bone.From;
            var part = Mathf.Clamp01(Vector2.Dot(place - bone.From, along) / Mathf.Max(along.sqrMagnitude, 1e-9f));
            var width = Mathf.Lerp(bone.FromWidth, bone.ToWidth, part);
            smallest = Mathf.Min(smallest, Vector2.Distance(place, bone.From + along * part) - width);
        }

        return smallest;
    }

    /// <summary>For the shader.</summary>
    /// <param name="start">Where this hand begins in both lists</param>
    public void Write(Vector4[] ends, Vector4[] widths, int start)
    {
        for (var i = 0; i < _bones.Count; i++)
        {
            var bone = _bones[i];
            ends[start + i] = new Vector4(bone.From.x, bone.From.y, bone.To.x, bone.To.y);
            widths[start + i] = new Vector4(bone.FromWidth, bone.ToWidth, bone.Finger, _lineWidth);
        }
    }
}
