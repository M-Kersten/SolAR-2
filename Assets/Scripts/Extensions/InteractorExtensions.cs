using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

public static class InteractorExtensions
{
    /// <summary>Lets the controller buzz. Hands have no motor, so for them nothing happens.</summary>
    public static void Vibrate(this IXRInteractor interactor, float strength, float duration)
    {
        var haptics = ((Component)interactor).GetComponentInParent<HapticImpulsePlayer>();
        if (haptics != null)
            haptics.SendHapticImpulse(strength, duration);
    }
}
