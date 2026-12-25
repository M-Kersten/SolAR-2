using System;
using System.Linq;
using UnityEngine;

public class BotModel : MonoBehaviour
{
    public StateIconPreset[] StatePresets;
    [Tooltip("What the robot answers when the player points at it")]
    public GuideInfo Guide;

    /// <summary>The handle to hold, with which hand, and whether to jump there instead of flying.</summary>
    public event Action<Transform, BotHand, bool> OnHold;
    /// <summary>The place to stay at, and whether to be there at once.</summary>
    public event Action<Transform, bool> OnStand;
    public event Action OnBackToPlayer;
    public event Action OnBotStateChanged;
    /// <summary>What the robot points at while it stays next to the player, and for how long.</summary>
    public event Action<Transform, float> OnPointedAt;
    /// <summary>On a planet: the player asked what comes next. That is this place, or null when it is in space.</summary>
    public event Action<LandmarkView> OnShowedWay;
    /// <summary>On a planet: the robot asks if the player wants to go back to space, or it doesn't any more.</summary>
    public event Action OnFlightOfferedChanged;
    /// <summary>The robot asks for the hand of the player, or it doesn't need that any more.</summary>
    public event Action OnHandAskedChanged;
    /// <summary>
    /// The player said yes to what the robot asked. When that was a trip, it starts in a moment. Passes the hand that took the
    /// one of the robot, or null.
    /// </summary>
    public event Action<Transform> OnHeardYes;

    public BotState CurrentBotState { get; private set; }
    /// <summary>What the robot holds, or null.</summary>
    public Transform Handle { get; private set; }
    public BotHand Hand { get; private set; }
    /// <summary>Where the robot stays, or null.</summary>
    public Transform Place { get; private set; }
    /// <summary>What the robot points at while it stays there, and with which hand. Null when it points at nothing.</summary>
    public (Transform Target, BotHand Hand)? Pointing { get; private set; }
    public bool IsFlightOffered { get; private set; }
    /// <summary>The robot wants to look around hand in hand. Also when it already holds the hand of the player.</summary>
    public bool IsHandAsked { get; private set; }
    public bool IsHoldingHands => CurrentBotState == BotState.HoldHand;
    /// <summary>The robot has asked something, and holds out its hand. Taking that is a yes.</summary>
    public bool IsAsking => CurrentBotState is BotState.OfferTrip or BotState.OfferFlight or BotState.OfferHand;

    /// <summary>Moves with the robot and looks along Z, like the robot. Its scale is 1 when the robot has its full size.</summary>
    public Transform Backpack { get; internal set; }
    /// <summary>The hand that the robot holds out when it asks something.</summary>
    public Transform OfferedHand { get; internal set; }

    public StateIconPreset CurrentStateInfo()
    {
        return StatePresets.Single(item => item.State == CurrentBotState);
    }

    internal void UpdateBotState(BotState state)
    {
        CurrentBotState = state;
        OnBotStateChanged?.Invoke();
    }

    internal void Hold(Transform handle, BotHand hand, bool immediate)
    {
        LetGo();
        Handle = handle;
        Hand = hand;
        OnHold?.Invoke(handle, hand, immediate);
    }

    internal void Stand(Transform place, (Transform Target, BotHand Hand)? pointing, bool immediate)
    {
        LetGo();
        Place = place;
        Pointing = pointing;
        OnStand?.Invoke(place, immediate);
    }

    internal void BackToPlayer()
    {
        LetGo();
        OnBackToPlayer?.Invoke();
    }

    internal void PointAt(Transform target, float duration) => OnPointedAt?.Invoke(target, duration);

    internal void ShowWay(LandmarkView place) => OnShowedWay?.Invoke(place);

    internal void OfferFlight(bool isOffered)
    {
        if (IsFlightOffered == isOffered)
            return;

        IsFlightOffered = isOffered;
        OnFlightOfferedChanged?.Invoke();
    }

    internal void AskForHand(bool isAsked)
    {
        if (IsHandAsked == isAsked)
            return;

        IsHandAsked = isAsked;
        OnHandAskedChanged?.Invoke();
    }

    internal void HearYes(Transform playerHand) => OnHeardYes?.Invoke(playerHand);

    private void LetGo()
    {
        Handle = null;
        Place = null;
        Pointing = null;
    }
}
