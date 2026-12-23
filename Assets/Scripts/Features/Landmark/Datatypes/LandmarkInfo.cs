using UnityEngine;

/// <summary>What the robot knows about a place on a planet that the player can travel to.</summary>
[CreateAssetMenu(fileName = "Landmark", menuName = "Landmark", order = 0)]
public class LandmarkInfo : ScriptableObject
{
    [Tooltip("On its tag. There is room for about ten letters")]
    public string Name;
    [Tooltip("What the robot asks when the player points at it")]
    public DialogItem InvitationDialog;
    [Tooltip("What the robot tells when the player gets there")]
    public DialogItem WelcomeDialog;
}
