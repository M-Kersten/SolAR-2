using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Hands;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>Where the wrist, the knuckles and the fingertips of a hand of the player are. A controller has none of those.</summary>
public class HandJoints
{
    /// <summary>The wrist, and then four for each finger: from the thumb to the little finger, and from the hand to the tip.</summary>
    public const int Count = 21;

    private static readonly XRHandJointID[] Order =
    {
        XRHandJointID.Wrist,
        XRHandJointID.ThumbMetacarpal, XRHandJointID.ThumbProximal, XRHandJointID.ThumbDistal, XRHandJointID.ThumbTip,
        XRHandJointID.IndexProximal, XRHandJointID.IndexIntermediate, XRHandJointID.IndexDistal, XRHandJointID.IndexTip,
        XRHandJointID.MiddleProximal, XRHandJointID.MiddleIntermediate, XRHandJointID.MiddleDistal, XRHandJointID.MiddleTip,
        XRHandJointID.RingProximal, XRHandJointID.RingIntermediate, XRHandJointID.RingDistal, XRHandJointID.RingTip,
        XRHandJointID.LittleProximal, XRHandJointID.LittleIntermediate, XRHandJointID.LittleDistal, XRHandJointID.LittleTip
    };

    private readonly List<XRHandSubsystem> _subsystems = new();
    private readonly PlayerRig _playerRig = App.Get<PlayerRig>();

    /// <summary>False when the headset doesn't see that whole hand.</summary>
    /// <param name="joints">Gets the places in the world</param>
    public bool TryRead(InteractorHandedness side, Vector3[] joints)
    {
        SubsystemManager.GetSubsystems(_subsystems);
        if (_subsystems.Count == 0)
            return false;

        var hand = side == InteractorHandedness.Left ? _subsystems[0].leftHand : _subsystems[0].rightHand;
        if (!hand.isTracked)
            return false;

        for (var i = 0; i < Count; i++)
        {
            if (!hand.GetJoint(Order[i]).TryGetPose(out var pose))
                return false;

            joints[i] = pose.GetTransformedBy(_playerRig.TrackingSpace).position;
        }

        return true;
    }
}
