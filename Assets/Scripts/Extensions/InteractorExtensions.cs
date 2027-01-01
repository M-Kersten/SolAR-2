using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Casters;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Visuals;

public static class InteractorExtensions
{
    /// <summary>Lets the controller buzz. Hands have no motor, so for them nothing happens.</summary>
    public static void Vibrate(this IXRInteractor interactor, float strength, float duration)
    {
        var haptics = ((Component)interactor).GetComponentInParent<HapticImpulsePlayer>();
        if (haptics != null)
            haptics.SendHapticImpulse(strength, duration);
    }

    /// <summary>
    /// Where the beam starts, and where it goes to. The toolkit keeps that steady for a hand that trembles, but only while the
    /// beam is used. For a hand that touches something it would stay behind, so then this is the hand without that.
    /// </summary>
    public static Transform BeamOrigin(this NearFarInteractor pointer)
    {
        var caster = (InteractionCasterBase)pointer.farInteractionCaster;
        return pointer.IsTouching() ? caster.castOrigin : caster.effectiveCastOrigin;
    }

    /// <summary>Where the hand itself is, or the controller.</summary>
    public static Transform HandOrigin(this NearFarInteractor pointer)
    {
        return ((InteractionCasterBase)pointer.nearInteractionCaster).effectiveCastOrigin;
    }

    /// <summary>The hand is so close to something that it touches it. The beam is not used then, and where it ended is old.</summary>
    public static bool IsTouching(this NearFarInteractor pointer)
    {
        return pointer.interactablesHovered.Count > 0 && pointer.TryGetCurveEndPoint(out _) == EndPointType.None;
    }
}
