using System;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Filtering;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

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

    [SerializeField, Tooltip("Pointing at it and holding still is not enough, because the player would lose something")]
    private bool _needsPress;

    private BoxCollider _target;
    private XRSimpleInteractable _interactable;

    public event Action<bool> OnPointedAtChanged;
    public event Action OnPressed;

    /// <summary>The hand of the last press.</summary>
    public InteractorHandedness PressedBy { get; private set; }

    /// <summary>The hand that pointed at it or pressed it last.</summary>
    public InteractorHandedness UsedBy { get; private set; }

    /// <summary>Pointing at it and holding still doesn't count as a press.</summary>
    public bool NeedsPress { get => _needsPress; set => _needsPress = value; }
    /// <summary>It shows itself how long the player holds still, so no circle is drawn around it.</summary>
    public bool ShowsHolding { get; set; }
    /// <summary>From 0 to 1: how long the player already points at it and holds still.</summary>
    public float Held { get; set; }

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

    /// <summary>For a prop at one of the player's hands: that hand can't press what it carries itself.</summary>
    public void IgnoreHand(InteractorHandedness hand)
    {
        _interactable.hoverFilters.Add(new XRHoverFilterDelegate((interactor, _) => interactor.handedness != hand));
        _interactable.selectFilters.Add(new XRSelectFilterDelegate((interactor, _) => interactor.handedness != hand));
    }

    private void PointAt(HoverEnterEventArgs args)
    {
        args.interactorObject.Vibrate(TickStrength, TickDuration);
        UsedBy = args.interactorObject.handedness;
        OnPointedAtChanged?.Invoke(true);
    }

    private void Press(SelectEnterEventArgs args)
    {
        args.interactorObject.Vibrate(PressStrength, PressDuration);
        PressedBy = UsedBy = args.interactorObject.handedness;
        OnPressed?.Invoke();
    }
}
