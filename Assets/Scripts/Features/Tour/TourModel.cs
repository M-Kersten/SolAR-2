using System.Linq;
using UnityEngine;

/// <summary>
/// Where the player can go: past the planets one after the other, in the order of the story. A planet opens when the player
/// comes back from the one before it, and then it stays open. The full game goes past all of them, the demo past a few.
/// </summary>
public class TourModel : MonoBehaviour
{
    [SerializeField]
    private TourInfo _demo;

    [SerializeField, Tooltip("The full game")]
    private TourInfo _full;

    private PassportModel _passportModel;

    private void Awake()
    {
        _passportModel = App.Get<PassportModel>();
    }

    public bool IsDemo => Edition.IsDemo;
    public DialogItem HomeDialog => Tour.HomeDialog;
    /// <summary>
    /// First past all planets. In the full game then back to who has not answered yet, and home to tell the answers. Null when
    /// the player has made the whole tour.
    /// </summary>
    public TourStop NextStop
    {
        get
        {
            var next = Tour.Stops.FirstOrDefault(stop => !_passportModel.HasPassed(stop.Planet.Name));
            if (next != null || IsDemo)
                return next;

            return NextAnswer != null ? StopAt(NextAnswer) : IsGoingHome ? Home : null;
        }
    }
    /// <summary>
    /// Where the player finds the next answer to the question of the story. Who already answered doesn't count any more, also
    /// when the player is still there. Null when there is nobody left on this tour.
    /// </summary>
    public PlanetInfo NextAnswer
    {
        get
        {
            var silent = Tour.Stops.Select(stop => stop.Planet).Where(planet => !_passportModel.HasAnswer(planet.Name)).ToArray();
            // First the way that the story goes, and then who they passed by
            return silent.FirstOrDefault(planet => !_passportModel.HasPassed(planet.Name)) ?? silent.FirstOrDefault();
        }
    }
    /// <summary>Everybody has answered, and the one who asked is still waiting where the tour began.</summary>
    public bool IsGoingHome => !IsDemo && _passportModel.HasAllAnswers && !_passportModel.IsStoryTold;
    /// <summary>Only the demo ends. In the full game the player can go back to every planet.</summary>
    public bool IsFinished => IsDemo && NextStop == null;
    /// <summary>The player has not been anywhere yet.</summary>
    public bool IsAtStart => IsDemo && NextStop == _demo.Stops[0];

    private TourInfo Tour => IsDemo ? _demo : _full;
    private TourStop Home => new() { Planet = Tour.Stops[0].Planet, CallDialog = HomeDialog };

    /// <summary>Null when the player needs no help with it.</summary>
    public HelpLine HelpWith(HelpStep step) => Tour.Help.FirstOrDefault(line => line.Step == step);

    /// <summary>Null when the tour doesn't go there.</summary>
    public TourStop StopAt(PlanetInfo planet) => Tour.Stops.FirstOrDefault(stop => stop.Planet == planet);

    /// <summary>The player can go there now, or later.</summary>
    public bool Includes(PlanetInfo planet) => planet.CanLand && StopAt(planet) != null;

    /// <summary>The player can go there now.</summary>
    public bool IsOpen(PlanetInfo planet)
    {
        return Includes(planet)
            && (Edition.OpensAllPlanets || _passportModel.HasVisited(planet.Name) || NextStop.Planet == planet);
    }
}
