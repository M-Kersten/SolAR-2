using UnityEngine;

/// <summary>What the robot knows about a place on a planet that the player can travel to.</summary>
[CreateAssetMenu(fileName = "Landmark", menuName = "Landmark", order = 0)]
public class LandmarkInfo : ScriptableObject
{
    [Tooltip("On its tag. There is room for about ten letters")]
    public string Name;
    [Tooltip("What the robot asks when the player points at it. For somebody nearby: how the robot draws attention to them")]
    public DialogItem InvitationDialog;
    [Tooltip("What the robot tells when the player gets there, or points at somebody nearby")]
    public DialogItem WelcomeDialog;
    [Tooltip("What the robot says after that, the first time since the landing")]
    public Remark[] Remarks = { };
    [Tooltip("When the lookout deck sails there: the name of a prefab in Resources/Places. Its pictures are large, so they are only in memory during the visit")]
    public string PaintedStop;
    [Range(-1, 1), Tooltip("How the deck sails there: -1 = straight down, 0 = level, 1 = straight up")]
    public float Climb;
    [Tooltip("A place on the side, for who is curious. It opens after the answer to the question of the story, and the tour doesn't wait for it")]
    public bool IsDetour;
    [Tooltip("For somebody who only shows up when the player has done something: the place where that happens. Empty for everybody who is simply there")]
    public LandmarkInfo TurnsUpAt;

    public bool IsPaintedStop => !string.IsNullOrEmpty(PaintedStop);
}
