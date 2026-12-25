using System.Collections.Generic;
using Object = UnityEngine.Object;

/// <summary>What the player has to do at one moment, and what they need for that.</summary>
public readonly struct HelpMoment
{
    public HelpMoment(HelpStep step, Object about = null, params HelpTarget[] targets)
    {
        Step = step;
        About = about;
        Targets = targets;
    }

    public HelpStep Step { get; }
    /// <summary>The planet or the landmark that it is about. Null when there is only one of its kind.</summary>
    public Object About { get; }
    /// <summary>More than one when the player can choose.</summary>
    public IReadOnlyList<HelpTarget> Targets { get; }

    public bool IsSameAs(HelpMoment other) => Step == other.Step && About == other.About;
}
