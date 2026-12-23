using System;
using System.Linq;
using UnityEngine;

public class BotModel : MonoBehaviour
{
    public StateIconPreset[] StatePresets;

    /// <summary>The position, and whether to jump there instead of flying.</summary>
    public event Action<Vector3, bool> OnGoToPlanet;
    public event Action<Vector3, bool> OnGoToPosition;
    public event Action OnBackToPlayer;
    public event Action OnBotStateChanged;

    public BotState CurrentBotState { get; private set; }

    public StateIconPreset CurrentStateInfo()
    {
        return StatePresets.Single(item => item.State == CurrentBotState);
    }

    internal void UpdateBotState(BotState state)
    {
        CurrentBotState = state;
        OnBotStateChanged?.Invoke();
    }

    internal void GoToPlanet(Vector3 location)
    {
        UpdateBotState(BotState.Visit);
        OnGoToPlanet?.Invoke(location, false);
    }

    internal void GoToPosition(Vector3 location, bool immediate)
    {
        OnGoToPosition?.Invoke(location, immediate);
    }

    internal void BackToPlayer()
    {
        OnBackToPlayer?.Invoke();
    }
}
