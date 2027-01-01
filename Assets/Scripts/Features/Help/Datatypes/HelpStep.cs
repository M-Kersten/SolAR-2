/// <summary>What the player has to do now.</summary>
public enum HelpStep
{
    /// <summary>Nothing, or whatever they like.</summary>
    None,
    RingBell,
    Explore,
    GrabSun,
    PlaceSun,
    ChoosePlanet,
    Land,
    LeavePoster,
    ClosePassport,
    GoToLandmark,
    SayYes,
    TakeAntenna,
    TakeMug,
    CleanStone,
    /// <summary>One of them is the right answer, so the guide doesn't say which.</summary>
    ChooseStone,
    StampGuidePassport,
    BackToSpace,
    /// <summary>Point at what there is to see, at a place on the side.</summary>
    TrySight,
    /// <summary>The robot gives something, such as its mirror.</summary>
    TakeThing
}
