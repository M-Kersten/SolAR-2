using System;
using UnityEngine;

public class FaderModel : MonoBehaviour
{
    [SerializeField, Tooltip("In seconds")]
    private float _toBlack = .35f;

    [SerializeField, Tooltip("In seconds. It is longer, because the eyes have to find out where they are")]
    private float _fromBlack = .9f;

    [SerializeField, Tooltip("In seconds, from the moment that the new place is ready")]
    private float _shortestBlack = .15f;

    private Action _whileBlack;

    public event Action OnFadeStart;
    /// <summary>The new place is ready, and starts to show.</summary>
    public event Action OnReveal;

    public float ToBlack => _toBlack;
    public float FromBlack => _fromBlack;
    public float ShortestBlack => _shortestBlack;
    public bool IsFading { get; private set; }

    /// <summary>
    /// Fades to black, runs the action while nothing is visible, and fades back in. A request during a running fade is
    /// ignored, so selecting something twice can't run a transition twice.
    /// </summary>
    public void FadeThrough(Action whileBlack)
    {
        if (IsFading)
            return;

        IsFading = true;
        _whileBlack = whileBlack;
        OnFadeStart?.Invoke();
    }

    internal void ReachBlack()
    {
        _whileBlack();
    }

    internal void Reveal()
    {
        OnReveal?.Invoke();
    }

    internal void CompleteFade()
    {
        IsFading = false;
    }
}
