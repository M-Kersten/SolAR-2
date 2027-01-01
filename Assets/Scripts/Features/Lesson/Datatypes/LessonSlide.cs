using System;
using UnityEngine;

/// <summary>One page of a lesson: a picture with a line below it, and a paragraph beside it.</summary>
[Serializable]
public class LessonSlide
{
    [Tooltip("One line, so at most about 23 letters")]
    public string Title;
    [TextArea(4, 12), Tooltip("At most about 65 words. A new word that matters goes between <b> and </b>")]
    public string Text;
    [Tooltip("The guide tells the text, in English. Filled by Docs/Characters/Voices/to_unity.py")]
    public AudioClip Voice;
    [Tooltip("Square, 1024 pixels")]
    public Texture2D Picture;
    [TextArea, Tooltip("What the picture is and who made it, in at most two lines")]
    public string Caption;
    [Tooltip("Younger players never see it, and don't know that it is there")]
    public bool IsForTeens;
}
