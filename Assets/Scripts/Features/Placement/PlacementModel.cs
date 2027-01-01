using System;
using UnityEngine;

public class PlacementModel : MonoBehaviour
{
    public SolarPlacementView SolarSystem;

    [Tooltip("How far in front of the player the sun appears, in metres")]
    public float SpawnDistance;

    [Tooltip("How far below eye level the sun appears, in metres")]
    public float SpawnDrop = .25f;

    [Tooltip("What the robot asks when the player has let go of the sun")]
    public DialogItem QuestionDialog;

    [Header("The planets are born, for the first time")]
    [Tooltip("What the robot tells meanwhile, from the dust to the giant planets. When it says them is in BirthTimes")]
    public DialogItem[] BirthDialogs;

    [Tooltip("What the robot says when all planets are in their place")]
    public DialogItem BornDialog;

    /// <summary>
    /// The sun stays where it is, and the planets are born around it. Passes when everything happens. It takes a lot longer the
    /// first time.
    /// </summary>
    public event Action<BirthTimes> OnBirth;

    /// <summary>The player knows how to grab the sun.</summary>
    public bool HasBeenGrabbed { get; private set; }

    /// <summary>Where the sun appears.</summary>
    public Vector3 Spot { get; internal set; }

    /// <summary>What gives light in the player's room: the sun, or the light that is going to be the sun. Null at the kiosk.</summary>
    public Transform Light { get; internal set; }

    /// <summary>The planets are being born. That is something to look at, so nothing else asks for attention.</summary>
    public bool IsBirth { get; private set; }

    /// <summary>This player has already seen how the planets were born.</summary>
    public bool HasSeenBirth { get; private set; }

    internal void StartPlacing() => HasBeenGrabbed = false;

    internal void GrabSolarSystem() => HasBeenGrabbed = true;

    internal void BeginBirth()
    {
        IsBirth = true;
        OnBirth?.Invoke(HasSeenBirth ? BirthTimes.Again : BirthTimes.First);
    }

    internal void EndBirth()
    {
        IsBirth = false;
        HasSeenBirth = true;
    }

    /// <summary>The player is back at the kiosk, and maybe it is somebody else.</summary>
    internal void ForgetBirth()
    {
        IsBirth = false;
        HasSeenBirth = false;
    }
}
