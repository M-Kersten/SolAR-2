using System;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>
/// A part of a prop that the player can press from a distance or with a finger. Only the target is here, and it never
/// moves. The visible part can move freely, so the player doesn't lose it while they press. Wakes up before the views.
/// </summary>
[DefaultExecutionOrder(-50)]
[RequireComponent(typeof(BoxCollider), typeof(XRSimpleInteractable))]
public class PropButton : MonoBehaviour
{
    private const float TickStrength = .15f;
    private const float TickDuration = .02f;
    private const float PressStrength = .7f;
    private const float PressDuration = .035f;

    private BoxCollider _target;
    private XRSimpleInteractable _interactable;

    public event Action<bool> OnPointedAtChanged;
    public event Action OnPressed;

    private void Awake()
    {
        _target = GetComponent<BoxCollider>();
        _interactable = GetComponent<XRSimpleInteractable>();
        _interactable.firstHoverEntered.AddListener(PointAt);
        _interactable.lastHoverExited.AddListener(_ => OnPointedAtChanged?.Invoke(false));
        _interactable.selectEntered.AddListener(Press);
    }

    /// <summary>A button that is off doesn't stop the player from pointing at what is behind it.</summary>
    public void SetEnabled(bool isEnabled)
    {
        _target.enabled = isEnabled;
        _interactable.enabled = isEnabled;
    }

    private void PointAt(HoverEnterEventArgs args)
    {
        args.interactorObject.Vibrate(TickStrength, TickDuration);
        OnPointedAtChanged?.Invoke(true);
    }

    private void Press(SelectEnterEventArgs args)
    {
        args.interactorObject.Vibrate(PressStrength, PressDuration);
        OnPressed?.Invoke();
    }
}
