using System;
using UnityEngine;

public class FaderModel : MonoBehaviour
{
    [SerializeField]
    private float fadeDuration;

    private Action _whileBlack;

    public event Action OnFadeStart;

    public float FadeDuration => fadeDuration;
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

    internal void CompleteFade()
    {
        IsFading = false;
    }
}
