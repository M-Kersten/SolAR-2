using UnityEngine;

/// <summary>What is printed in the passport: the page with the story, and then a page for every trip.</summary>
[CreateAssetMenu(fileName = "Passport", menuName = "Passport", order = 1)]
public class PassportInfo : ScriptableObject
{
    [Header("The story")]
    [TextArea, Tooltip("What the whole journey is about, in two lines")]
    public string Question;
    public Texture2D Asker;
    [TextArea, Tooltip("The same, as long as nobody has asked that yet")]
    public string FirstQuestion;
    public Texture2D FirstAsker;
    [Tooltip("In the order of the journey. The first one asks the question, and at the end hears all answers")]
    public PassportFriend[] Friends = { };

    [Header("The trips")]
    [Tooltip("In the order of the pages. A page stays out as long as the player can't go there")]
    public PassportTrip[] Trips = { };
}
