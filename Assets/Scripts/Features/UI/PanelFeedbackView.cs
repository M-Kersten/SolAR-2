using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using UnityEngine.XR.Interaction.Toolkit.UI;

/// <summary>Lets the player feel and hear the controls on panels: a tick when pointing at one, a click when pressing it.</summary>
[RequireComponent(typeof(AudioSource))]
public class PanelFeedbackView : MonoBehaviour
{
    private const float TickStrength = .15f;
    private const float TickDuration = .02f;
    private const float ClickStrength = .4f;
    private const float ClickDuration = .05f;

    public AudioClip ClickSound;

    private readonly Dictionary<GameObject, HapticImpulsePlayer> _pointingAt = new();
    private readonly List<IUIHoverInteractor> _interactors = new();
    private AudioSource _audioSource;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        WorldPanel.OnControlPressed += Click;

        var rig = App.Get<PlayerRig>();
        foreach (var interactor in rig.GetComponentsInChildren<NearFarInteractor>(true))
            _interactors.Add(interactor);
        foreach (var interactor in rig.GetComponentsInChildren<XRPokeInteractor>(true))
            _interactors.Add(interactor);
        foreach (var interactor in _interactors)
            interactor.uiHoverEntered.AddListener(Tick);
    }

    private void OnDestroy()
    {
        WorldPanel.OnControlPressed -= Click;
        foreach (var interactor in _interactors)
            interactor.uiHoverEntered.RemoveListener(Tick);
    }

    private void Tick(UIHoverEventArgs args)
    {
        // Hands have no motor, so for them there is no player.
        var haptics = ((Component)args.interactorObject).GetComponentInParent<HapticImpulsePlayer>();
        _pointingAt[args.uiObject] = haptics;

        if (haptics != null && WorldPanel.IsControl(args.visualElement))
            haptics.SendHapticImpulse(TickStrength, TickDuration);
    }

    private void Click(WorldPanel panel)
    {
        transform.position = panel.transform.position;
        _audioSource.PlayOneShot(ClickSound);

        if (_pointingAt.TryGetValue(panel.gameObject, out var haptics) && haptics != null)
            haptics.SendHapticImpulse(ClickStrength, ClickDuration);
    }
}
