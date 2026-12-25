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

    public static void PutAt(this VisualElement element, Rect place)
    {
        element.style.position = Position.Absolute;
        element.style.left = place.x;
        element.style.top = place.y;
        element.style.width = place.width;
        element.style.height = place.height;
    }

    /// <summary>Adds a square picture or shape around a point.</summary>
    public static VisualElement AddMark(this VisualElement parent, string style, Vector2 middle, float size)
    {
        var mark = new VisualElement();
        mark.AddToClassList(style);
        mark.PutAt(new Rect(middle - Vector2.one * (size / 2), Vector2.one * size));
        parent.Add(mark);
        return mark;
    }

    public static VisualElement AddCircle(this VisualElement parent, string style, Vector2 middle, float radius)
    {
        var circle = parent.AddMark(style, middle, radius * 2);
        circle.style.borderTopLeftRadius = circle.style.borderTopRightRadius = radius;
        circle.style.borderBottomLeftRadius = circle.style.borderBottomRightRadius = radius;
        return circle;
    }
}
