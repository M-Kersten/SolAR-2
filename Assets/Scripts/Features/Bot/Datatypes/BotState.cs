/// <summary>What a tap on the robot does. The icon on its belly shows it, and is green when the robot waits for a yes.</summary>
[System.Serializable]
public enum BotState
{
    /// <summary>Nothing useful: it has something in its hands, or is on its way.</summary>
    Idle,
    /// <summary>Land on the planet of the poster.</summary>
    Visit,
    /// <summary>Ask where the player is, and what comes next.</summary>
    Listen,
    /// <summary>Yes, to the landmark that the robot asks about.</summary>
    OfferTrip,
    /// <summary>Yes, back to space.</summary>
    OfferFlight,
    /// <summary>Yes, let's look around hand in hand.</summary>
    OfferHand,
    /// <summary>Nothing useful: it holds the hand of the player.</summary>
    HoldHand,
    /// <summary>Yes, the sun stays where it is.</summary>
    OfferPlace,
    /// <summary>Take what the robot has in its hand.</summary>
    OfferThing
}
