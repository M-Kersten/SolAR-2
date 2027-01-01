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

    /// <summary>
    /// Words on one line that are wider than their place get smaller letters, because in another language they are longer.
    /// Only works when the layout is there, so a frame after the words are.
    /// </summary>
    public static void ShrinkToFit(this VisualElement sheet)
    {
        // A list, because it changes them
        foreach (var words in sheet.Query<TextElement>().ToList())
        {
            var style = words.resolvedStyle;
            if (style.whiteSpace != WhiteSpace.NoWrap || string.IsNullOrEmpty(words.text))
                continue;

            var width = words.MeasureTextSize(words.text, 0, VisualElement.MeasureMode.Undefined, 0,
                VisualElement.MeasureMode.Undefined).x;
            // Beside an icon they can also run off the side of what they stand on
            var room = Mathf.Min(words.contentRect.width, words.parent.contentRect.xMax - words.layout.xMin);
            if (width > room + 1 && room > 0)
                words.style.fontSize = style.fontSize * (room / width);
        }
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
        return parent.AddEllipse(style, middle, Vector2.one * radius);
    }

    /// <param name="radius">To the side and up</param>
    public static VisualElement AddEllipse(this VisualElement parent, string style, Vector2 middle, Vector2 radius)
    {
        var ellipse = parent.AddMark(style, middle, 0);
        ellipse.PutAt(new Rect(middle - radius, radius * 2));
        var round = Length.Percent(50);
        ellipse.style.borderTopLeftRadius = ellipse.style.borderTopRightRadius = round;
        ellipse.style.borderBottomLeftRadius = ellipse.style.borderBottomRightRadius = round;
        return ellipse;
    }

    /// <summary>Adds the photo of a lesson. It has the size from the style sheet, so a part of the picture falls off.</summary>
    public static VisualElement AddPhoto(this VisualElement parent, string style, LessonInfo lesson)
    {
        var photo = new VisualElement();
        photo.AddToClassList(style);
        photo.style.backgroundImage = lesson.Photo;
        photo.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
        photo.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, Length.Percent(lesson.PhotoPart * 100));
        parent.Add(photo);
        return photo;
    }
}
