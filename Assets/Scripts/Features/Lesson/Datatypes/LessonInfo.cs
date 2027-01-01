using System.Linq;
using UnityEngine;

/// <summary>What a trip was about, told like a chapter of a textbook. The guide shows it on a screen, one slide at a time.</summary>
[CreateAssetMenu(fileName = "Lesson", menuName = "Lesson", order = 2)]
public class LessonInfo : ScriptableObject
{
    [Header("The photo in the passport that opens it")]
    [Tooltip("Square")]
    public Texture2D Photo;
    [Tooltip("One line, so at most about 16 letters")]
    public string PhotoName;
    [Range(0, 1), Tooltip("The photo is less high than its picture. 0 shows the top of it, 1 the bottom")]
    public float PhotoPart = .5f;

    [Header("The screen")]
    public LessonSlide[] Slides = { };

    /// <summary>Teens get one more at the end: what is measured, what is worked out, and what nobody knows yet.</summary>
    public LessonSlide[] SlidesFor(Audience audience)
    {
        return audience == Audience.Teens ? Slides : Slides.Where(slide => !slide.IsForTeens).ToArray();
    }
}
