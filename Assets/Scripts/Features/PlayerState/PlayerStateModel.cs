using System;
using UnityEngine;

public class PlayerStateModel : MonoBehaviour
{
    public event Action<PlayerState> OnStateChanged;

    public PlayerState CurrentPlayerState { get; private set; }

    internal void UpdateState(PlayerState state)
    {
        CurrentPlayerState = state;
        OnStateChanged?.Invoke(state);
    }
}
