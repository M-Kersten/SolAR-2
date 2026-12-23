using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>The trips that the player has made. Kept between sessions.</summary>
public class PassportModel : MonoBehaviour
{
    private const string TripsKey = "PassportTrips";
    private const char Separator = ',';

    [SerializeField]
    private PassportInfo _info;

    private readonly HashSet<string> _visited = new();

    /// <summary>The player made a new trip, so the pages have to be printed again.</summary>
    public event Action OnTripAdded;

    /// <summary>The trips that can be made in this version of the game, in the order of the pages.</summary>
    public PassportTrip[] Trips { get; private set; }
    public FirstVisit[] FirstVisits => _info.FirstVisits;
    /// <summary>A trip that the guide still has to put a stamp on. Null when there is none.</summary>
    public PassportTrip Waiting { get; private set; }

    private void Awake()
    {
        Trips = _info.Trips.Where(trip => trip.CanBeMade).ToArray();
        _visited.UnionWith(PlayerPrefs.GetString(TripsKey).Split(Separator, StringSplitOptions.RemoveEmptyEntries));
    }

    public bool HasMade(PassportTrip trip) => trip.Planets.Any(planet => HasVisited(planet.Name));

    public bool Knows(FirstVisit visit) => visit.Planets.Length == 0 || visit.Planets.Any(HasVisited);

    private bool HasVisited(PlanetName planet) => _visited.Contains(planet.ToString());

    /// <summary>
    /// Saves the trip at once. A player who stops before the guide could stamp it finds the stamp the next time.
    /// </summary>
    internal void Add(PlanetInfo planet)
    {
        var trip = Trips.FirstOrDefault(trip => trip.Planets.Contains(planet));
        var isNew = trip != null && !HasMade(trip);
        if (!_visited.Add(planet.Name.ToString()))
            return;

        PlayerPrefs.SetString(TripsKey, string.Join(Separator, _visited));
        PlayerPrefs.Save();
        if (!isNew)
            return;

        Waiting = trip;
        OnTripAdded?.Invoke();
    }

    internal void FinishStamp() => Waiting = null;
}
