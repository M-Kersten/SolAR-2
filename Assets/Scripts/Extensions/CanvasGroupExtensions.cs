using UnityEngine;

public static class CanvasGroupExtensions
{
    /// <summary>Shows or hides a canvas. A hidden canvas no longer blocks the player from pointing at what is behind it.</summary>
    public static void SetVisible(this CanvasGroup group, bool visible)
    {
        group.alpha = visible ? 1 : 0;
        group.interactable = visible;
        group.blocksRaycasts = visible;
    }
}
