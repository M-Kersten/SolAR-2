using System;

/// <summary>What is kept of one passport, exactly as it is in its file. Names instead of numbers, so a file from an older version still fits.</summary>
[Serializable]
public class SavedPassport
{
    /// <summary>Planets where the player has been.</summary>
    public string[] Trips = { };
    /// <summary>Places on those planets.</summary>
    public string[] Places = { };
    /// <summary>Planets where somebody answered the question of the story, from the first to the last one.</summary>
    public string[] Answers = { };
    /// <summary>Lessons that the player has looked at.</summary>
    public string[] Lessons = { };
    /// <summary>The one who asked has heard them all.</summary>
    public bool IsStoryTold;
    /// <summary>For whom the guide talks. Empty when the player never said how old they are.</summary>
    public string Audience = "";
    /// <summary>What the player drew on a stone on Mercury, as StoneDrawing writes it.</summary>
    public string Drawing = "";
}
