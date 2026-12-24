using UnityEngine;

/// <summary>What is printed in the passport: a page for every trip, and a last page about who came first.</summary>
[CreateAssetMenu(fileName = "Passport", menuName = "Passport", order = 1)]
public class PassportInfo : ScriptableObject
{
    [Tooltip("In the order of the pages. A page stays out as long as the player can't go there")]
    public PassportTrip[] Trips = { };
    [Tooltip("From the first to the latest")]
    public FirstVisit[] FirstVisits = { };
}
