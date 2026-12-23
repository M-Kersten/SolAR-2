using System;
using System.Linq;
using UnityEngine;

public class BotModel : MonoBehaviour
{
    public StateIconPreset[] StatePresets;

    /// <summary>The handle to hold, with which hand, and whether to jump there instead of flying.</summary>
    public event Action<Transform, BotHand, bool> OnHold;
    public event Action OnBackToPlayer;
    public event Action OnBotStateChanged;

    public BotState CurrentBotState { get; private set; }
    /// <summary>What the robot holds, or null.</summary>
    public Transform Handle { get; private set; }
    public BotHand Hand { get; private set; }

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
        Handle = handle;
        Hand = hand;
        OnHold?.Invoke(handle, hand, immediate);
    }

    internal void BackToPlayer()
    {
        Handle = null;
        OnBackToPlayer?.Invoke();
    }
}
