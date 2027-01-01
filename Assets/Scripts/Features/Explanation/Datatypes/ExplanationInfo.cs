using UnityEngine;

/// <summary>
/// For who is 13 or older: how something works inside, and how people found that out. It follows a line that everybody hears,
/// when the player has just finished something.
/// </summary>
[CreateAssetMenu(fileName = "Explanation", menuName = "Explanation", order = 4)]
public class ExplanationInfo : ScriptableObject
{
    [Tooltip("One after the other, and the drawing changes with every line. At most twelve words each")]
    public DialogItem[] Lines = { };

    [Tooltip("The robot tells it. Otherwise that is who the player is with")]
    public bool IsFromRobot;

    [Tooltip("What the player sees meanwhile. It has one step for every line")]
    public SketchView Sketch;
}
