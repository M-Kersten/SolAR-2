using UnityEngine;
using UnityEngine.UIElements;

public static class VisualElementExtensions
{
    /// <summary>
    /// Where something is on a sheet that is drawn into a texture: X, Y, width and height in texture coordinates.
    /// </summary>
    public static Vector4 PlaceOn(this VisualElement print, VisualElement sheet)
    {
        var place = print.worldBound;
        var whole = sheet.worldBound;
        if (place.yMax > whole.yMax || place.xMax > whole.xMax)
            Debug.LogError($"The printed sheet is full: '{print.name}' falls off. Make its texture higher.");

        // A panel counts from the top, a texture from the bottom
        return new Vector4(
            (place.x - whole.x) / whole.width,
            1 - (place.yMax - whole.y) / whole.height,
            place.width / whole.width,
            place.height / whole.height);
    }
}
