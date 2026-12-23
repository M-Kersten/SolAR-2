using System;
using UnityEngine;

public class GalaxyModel : MonoBehaviour
{
    public event Action<Vector3> OnZoomInStart;
    public event Action OnZoomOutStart;
    public event Action OnZoomInComplete;
    public event Action OnZoomOutComplete;
    public event Action OnStartGame;
    public event Action OnUncoupleStar;

    public float ScaleAmount;
    public float ZoomInDuration;

    public GalaxyButtonType SelectedGalaxyButtonType { get; internal set; }

    internal void StartGame()
    {
        OnStartGame?.Invoke();
    }

    internal void StartZooming(Vector3 pivot)
    {
        OnZoomInStart?.Invoke(pivot);
    }

    internal void StartZoomingOut()
    {
        OnZoomOutStart?.Invoke();
    }

    internal void FinishZoomingIn()
    {
        OnZoomInComplete?.Invoke();
    }

    internal void FinishZoomingOut()
    {
        OnZoomOutComplete?.Invoke();
    }

    internal void UnCoupleStar()
    {
        OnUncoupleStar?.Invoke();
    }
}
