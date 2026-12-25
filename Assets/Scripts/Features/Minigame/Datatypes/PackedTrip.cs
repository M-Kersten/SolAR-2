/// <summary>How a trip with a packed suitcase ends.</summary>
public class PackedTrip
{
    /// <summary>How long it works there.</summary>
    public int Minutes;
    /// <summary>Everything that is needed is in the suitcase.</summary>
    public bool IsRight;
    /// <summary>The air was too heavy.</summary>
    public bool IsCrushed;
    /// <summary>What the traveller says about it: the name of a line in the settings of the game.</summary>
    public string Answer;
    /// <summary>What the robot says after that.</summary>
    public string Tip;
    /// <summary>What comes back, so there is room to try something else. Null when everything is right.</summary>
    public TravelThing? GivesBack;
    /// <summary>The player now knows why that doesn't work here.</summary>
    public bool IsLearned;
}
