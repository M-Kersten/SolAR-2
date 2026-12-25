using System.Collections.Generic;
using System.Linq;

/// <summary>
/// The rules of the game "Pack the suitcase", without anything that you see. On Venus the heat comes from thick air on all
/// sides. Mercury has no air, so there it is the other way around: what fails on Venus is what helps.
/// </summary>
public static class SuitcaseRules
{
    /// <summary>In minutes. Its makers hoped for this.</summary>
    public const int BuiltFor = 32;
    /// <summary>In minutes. This is what Venera 13 did in 1982.</summary>
    public const int Lasted = 127;
    public const int PlacesToVenus = 3;
    public const int PlacesToMercury = 2;

    // Something is still missing. The blanket helps the most, and the ice bag a bit
    private const int LastsWithBlanket = 27;
    private const int LastsWithIce = 14;
    private const int LastsWithoutHelp = 6;
    private const int LastsWithoutShell = 1;

    private static readonly TravelThing[] ForVenus = { TravelThing.Shell, TravelThing.Blanket, TravelThing.IceBag };
    private static readonly TravelThing[] ForMercury = { TravelThing.Parasol, TravelThing.GoldFoil };

    /// <param name="packed">In the order in which the player chose them</param>
    public static PackedTrip GoToVenus(IReadOnlyList<TravelThing> packed)
    {
        var wrong = packed.Except(ForVenus).ToArray();
        if (!packed.Contains(TravelThing.Shell))
            return new PackedTrip { Minutes = LastsWithoutShell, IsCrushed = true, Answer = "Crushed", Tip = "Tip_Strong", GivesBack = wrong[0] };
        if (wrong.Length == 0)
            return new PackedTrip { Minutes = Lasted, IsRight = true, Answer = "Won", Tip = "Tip_Right" };

        var hasBlanket = packed.Contains(TravelThing.Blanket);
        return new PackedTrip
        {
            Minutes = hasBlanket ? LastsWithBlanket : packed.Contains(TravelThing.IceBag) ? LastsWithIce : LastsWithoutHelp,
            Answer = $"Venus_{wrong[0]}",
            Tip = hasBlanket ? "Tip_Close" : "Tip_Else",
            GivesBack = wrong[0],
            IsLearned = true,
        };
    }

    /// <summary>Nobody lands there, so this trip has no clock.</summary>
    public static PackedTrip GoToMercury(IReadOnlyList<TravelThing> packed)
    {
        var wrong = packed.Except(ForMercury).ToArray();
        return wrong.Length == 0
            ? new PackedTrip { IsRight = true, Answer = "Mercury_Won", Tip = "Mercury_Fact" }
            : new PackedTrip { Answer = $"Mercury_{wrong[0]}", Tip = "Tip_Shade", GivesBack = wrong[0] };
    }
}
