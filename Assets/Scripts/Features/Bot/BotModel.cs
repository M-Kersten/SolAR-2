using System;
using System.Linq;
using UnityEngine;

public class BotModel : MonoBehaviour
{
    public StateIconPreset[] StatePresets;

    /// <summary>The handle to hold, with which hand, and whether to jump there instead of flying.</summary>
    public event Action<Transform, BotHand, bool> OnHold;
    /// <summary>The place to stay at, the hand that points at something or null, and whether to be there at once.</summary>
    public event Action<Transform, BotHand?, bool> OnStand;
    public event Action OnBackToPlayer;
    public event Action OnBotStateChanged;

    public BotState CurrentBotState { get; private set; }
    /// <summary>What the robot holds, or null.</summary>
    public Transform Handle { get; private set; }
    public BotHand Hand { get; private set; }
    /// <summary>Where the robot stays, or null.</summary>
    public Transform Place { get; private set; }
    /// <summary>The hand that points at something while the robot stays there, or null.</summary>
    public BotHand? PointingHand { get; private set; }

    /// <summary>Moves with the robot and looks along Z, like the robot. Its scale is 1 when the robot has its full size.</summary>
    public Transform Backpack { get; internal set; }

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

    internal void Stand(Transform place, BotHand? pointingHand, bool immediate)
    {
        LetGo();
        Place = place;
        PointingHand = pointingHand;
        OnStand?.Invoke(place, pointingHand, immediate);
    }

    internal void BackToPlayer()
    {
        LetGo();
        OnBackToPlayer?.Invoke();
    }

    private void LetGo()
    {
        Handle = null;
        Place = null;
        PointingHand = null;
    }
}
