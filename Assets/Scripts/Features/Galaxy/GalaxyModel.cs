using System;
using UnityEngine;

public class GalaxyModel : MonoBehaviour
{
    public event Action OnZoomStarted;
    public event Action OnZoomCompleted;
    /// <summary>The player is back in the menu: everything about the galaxy goes back to how it was.</summary>
    public event Action OnReset;

    public float ScaleAmount;
    public float ZoomInDuration;

    public bool IsZooming { get; private set; }

    internal void StartZoom()
    {
        IsZooming = true;
        OnZoomStarted?.Invoke();
    }

    internal void CompleteZoom()
    {
        IsZooming = false;
        OnZoomCompleted?.Invoke();
    }

    internal void Reset()
    {
        IsZooming = false;
        OnReset?.Invoke();
    }
}
