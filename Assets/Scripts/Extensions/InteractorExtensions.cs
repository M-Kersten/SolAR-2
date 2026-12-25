using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Casters;

public static class InteractorExtensions
{
    /// <summary>Lets the controller buzz. Hands have no motor, so for them nothing happens.</summary>
    public static void Vibrate(this IXRInteractor interactor, float strength, float duration)
    {
        var haptics = ((Component)interactor).GetComponentInParent<HapticImpulsePlayer>();
        if (haptics != null)
            haptics.SendHapticImpulse(strength, duration);
    }

    /// <summary>Where the beam starts, and where it goes to.</summary>
    public static Transform BeamOrigin(this NearFarInteractor pointer)
    {
        return ((InteractionCasterBase)pointer.farInteractionCaster).effectiveCastOrigin;
    }

    /// <summary>
    /// Where the hand itself is, or the controller. Close to something that the player can touch the beam is not used, and
    /// then its origin stays behind.
    /// </summary>
    public static Transform HandOrigin(this NearFarInteractor pointer)
    {
        return ((InteractionCasterBase)pointer.nearInteractionCaster).effectiveCastOrigin;
    }
}
