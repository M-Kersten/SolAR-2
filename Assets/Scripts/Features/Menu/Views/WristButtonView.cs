using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using UnityEngine.XR.Hands;
using UnityEngine.XR.Interaction.Toolkit.Inputs;

/// <summary>
/// A small menu button at the player's left hand, for who doesn't know the menu button or gesture. It shows up when the
/// player looks at their left palm or controller.
/// </summary>
[RequireComponent(typeof(WorldPanel))]
public class WristButtonView : MonoBehaviour
{
    private const float MaxDistance = .8f;
    private const float LookAngle = 20;
    // Wider than the angle to show it, so the button doesn't flicker at the edge.
    private const float LookAwayAngle = 30;
    private const float PalmAngle = 50;
    private const float AbovePalm = .07f;
    private const float AboveController = .09f;

    private readonly List<XRHandSubsystem> _handSubsystems = new();
    private WorldPanel _panel;
    private MenuController _menuController;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private XRInputModalityManager _modality;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _modality = App.Get<XRInputModalityManager>();
    }

    private void Start()
    {
        _panel.Find<Button>("menu").clicked += _menuController.TogglePause;
    }

    private void Update()
    {
        var hasHand = TryGetPalm(out var position) || TryGetController(out position);
        var visible = hasHand && _menuController.CanPause && !_menuModel.IsOpen && IsLookingAt(position);

        if (visible)
            transform.position = position;

        _panel.SetVisible(visible);
    }

    private bool IsLookingAt(Vector3 position)
    {
        var head = _playerRig.Camera.transform;
        var toButton = position - head.position;
        return toButton.magnitude < MaxDistance
            && Vector3.Angle(head.forward, toButton) < (_panel.IsVisible ? LookAwayAngle : LookAngle);
    }

    private bool TryGetController(out Vector3 position)
    {
        var controller = _modality.leftController;
        position = controller.transform.position + Vector3.up * AboveController;
        return controller.activeInHierarchy;
    }

    private bool TryGetPalm(out Vector3 position)
    {
        position = default;
        if (!_modality.leftHand.activeInHierarchy)
            return false;

        SubsystemManager.GetSubsystems(_handSubsystems);
        if (_handSubsystems.Count == 0 || !_handSubsystems[0].leftHand.GetJoint(XRHandJointID.Palm).TryGetPose(out var palm))
            return false;

        palm = palm.GetTransformedBy(_playerRig.TrackingSpace);
        // The palm joint points out of the back of the hand.
        var outOfPalm = -palm.up;
        position = palm.position + outOfPalm * AbovePalm;
        return Vector3.Angle(outOfPalm, _playerRig.Camera.transform.position - palm.position) < PalmAngle;
    }
}
