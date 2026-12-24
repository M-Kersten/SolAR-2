using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Hands;
using UnityEngine.XR.Interaction.Toolkit.Inputs;

/// <summary>Where the closed passport belongs: above the player's left palm or left controller.</summary>
public class PassportWristView : MonoBehaviour
{
    private const float MaxDistance = .8f;
    private const float LookAngle = 20;
    // Wider than the angle to show it, so the passport doesn't flicker at the edge.
    private const float LookAwayAngle = 30;
    private const float PalmAngle = 50;
    private const float AbovePalm = .07f;
    private const float AboveController = .09f;

    private readonly List<XRHandSubsystem> _handSubsystems = new();
    private PlayerRig _playerRig;
    private XRInputModalityManager _modality;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _modality = App.Get<XRInputModalityManager>();
    }

    /// <summary>Whether the player looks at their palm or controller. It takes more to look away than to look at it.</summary>
    public bool IsLookedAt(bool wasLookedAt)
    {
        if (!TryGetPlace(out var place, out var showsPalm) || !showsPalm)
            return false;

        var head = _playerRig.Camera.transform;
        var toPlace = place - head.position;
        return toPlace.magnitude < MaxDistance
            && Vector3.Angle(head.forward, toPlace) < (wasLookedAt ? LookAwayAngle : LookAngle);
    }

    public bool TryGetPlace(out Vector3 place) => TryGetPlace(out place, out _);

    private bool TryGetPlace(out Vector3 place, out bool showsPalm)
    {
        if (TryGetPalm(out place, out showsPalm))
            return true;

        // A controller has no wrong side
        showsPalm = true;
        var controller = _modality.leftController;
        place = controller.transform.position + Vector3.up * AboveController;
        return controller.activeInHierarchy;
    }

    private bool TryGetPalm(out Vector3 place, out bool showsPalm)
    {
        place = default;
        showsPalm = false;
        if (!_modality.leftHand.activeInHierarchy)
            return false;

        SubsystemManager.GetSubsystems(_handSubsystems);
        if (_handSubsystems.Count == 0 || !_handSubsystems[0].leftHand.GetJoint(XRHandJointID.Palm).TryGetPose(out var palm))
            return false;

        palm = palm.GetTransformedBy(_playerRig.TrackingSpace);
        // The palm joint points out of the back of the hand.
        var outOfPalm = -palm.up;
        place = palm.position + outOfPalm * AbovePalm;
        showsPalm = Vector3.Angle(outOfPalm, _playerRig.Camera.transform.position - palm.position) < PalmAngle;
        return true;
    }
}
