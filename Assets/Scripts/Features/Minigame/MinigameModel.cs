using System;
using UnityEngine;

public class MinigameModel : MonoBehaviour
{
    [SerializeField]
    private float _timeLimit;

    public event Action OnMinigameStart;
    public event Action OnMinigameComplete;

    public MinigameType ActiveMinigame { get; private set; }
    public float SecondsLeft { get; internal set; }

    internal void StartNewMinigame(MinigameType type)
    {
        ActiveMinigame = type;
        SecondsLeft = _timeLimit;
        OnMinigameStart?.Invoke();
    }

    internal void CompleteMinigame()
    {
        SecondsLeft = 0;
        OnMinigameComplete?.Invoke();
    }
}
