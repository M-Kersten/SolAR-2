using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>How hard the player squeezes what they have in their hand, and where in that hand it is.</summary>
public class HandGrip
{
    // From the knuckle to the tip, as a part of how long the finger is
    private const float StraightFinger = .9f;
    private const float BentFinger = .45f;

    /// <summary>From the wrist to the knuckles, the hollow of the hand is this far.</summary>
    private const float HollowOfHand = .74f;
    /// <summary>In front of a controller, where the beam comes out. In metres.</summary>
    private static readonly Vector3 PlaceOnController = new(0, .012f, .05f);

    // Where they are in HandJoints
    private const int Wrist = 0;
    private const int FirstKnuckle = 5;
    private const int LastKnuckle = 17;
    private const int JointsInFinger = 4;

    private readonly HandJoints _handJoints = new();
    private readonly Vector3[] _joints = new Vector3[HandJoints.Count];
    private readonly PlayerRig _playerRig = App.Get<PlayerRig>();

    /// <summary>From 0 to 1. A controller has keys for it.</summary>
    public float Strength { get; private set; }
    /// <summary>The hollow of the hand. +Y goes out of it, and +Z along the fingers.</summary>
    public Pose Palm { get; private set; }

    /// <summary>For every frame. False when the headset loses the hand for a moment, and then nothing changes.</summary>
    public bool Read(InteractorHandedness side)
    {
        if (_handJoints.TryRead(side, _joints))
        {
            Strength = Mathf.InverseLerp(StraightFinger, BentFinger, Straightness());
            Palm = PalmOf(side);
            return true;
        }

        var pointer = _playerRig.PointerOf(side);
        if (pointer == null)
            return false;

        Strength = Mathf.Max(pointer.selectInput.ReadValue(), pointer.activateInput.ReadValue());
        var origin = pointer.HandOrigin();
        Palm = new Pose(origin.TransformPoint(PlaceOnController), origin.rotation);
        return true;
    }

    /// <summary>Of the four fingers together. The thumb stays out of it: it lies differently in every hand.</summary>
    private float Straightness()
    {
        var (reach, length) = (0f, 0f);
        for (var knuckle = FirstKnuckle; knuckle <= LastKnuckle; knuckle += JointsInFinger)
        {
            for (var i = 0; i < JointsInFinger - 1; i++)
                length += Vector3.Distance(_joints[knuckle + i], _joints[knuckle + i + 1]);
            reach += Vector3.Distance(_joints[knuckle], _joints[knuckle + JointsInFinger - 1]);
        }

        // A hand that is just found can be one single point
        return length > 0 ? reach / length : 1;
    }

    private Pose PalmOf(InteractorHandedness side)
    {
        var toFirst = _joints[FirstKnuckle] - _joints[Wrist];
        var toLast = _joints[LastKnuckle] - _joints[Wrist];
        // The back of a left hand is on the other side
        var outward = Vector3.Cross(toFirst, toLast) * (side == InteractorHandedness.Right ? -1 : 1);
        var along = (toFirst + toLast) / 2;
        return new Pose(_joints[Wrist] + along * HollowOfHand, Quaternion.LookRotation(along, outward));
    }
}
