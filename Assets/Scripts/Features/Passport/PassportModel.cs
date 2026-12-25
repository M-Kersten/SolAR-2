using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The trips that the player has made, and what they heard on the way. Kept between sessions as soon as somebody has asked the
/// question of the story, but not in the demo: there everybody starts anew.
/// </summary>
public class PassportModel : MonoBehaviour
{
    private const string TripsKey = "PassportTrips";
    private const string PlacesKey = "PassportPlaces";
    private const string AnswersKey = "PassportAnswers";
    /// <summary>After the answers: the one who asked has heard them all.</summary>
    private const string Told = "Told";
    private const char Separator = ',';

    [SerializeField]
    private PassportInfo _info;

    private readonly HashSet<string> _visited = new();
    private readonly HashSet<PlanetName> _passed = new();
    private readonly HashSet<string> _seen = new();
    private readonly List<PlanetName> _answers = new();

    /// <summary>The player made a new trip, or is somebody else, so the pages have to be printed again.</summary>
    public event Action OnTripsChanged;
    /// <summary>The stamp of a new trip touches the paper.</summary>
    public event Action OnStamped;
    /// <summary>There is a new line in the story.</summary>
    public event Action OnAnswered;
    /// <summary>The player has seen that line.</summary>
    public event Action OnWritten;

    /// <summary>The trips that can be made in this version of the game, in the order of the pages.</summary>
    public PassportTrip[] Trips { get; private set; }
    /// <summary>A trip that the guide still has to put a stamp on. Null when there is none.</summary>
    public PassportTrip Waiting { get; private set; }
    /// <summary>What is printed in the passport. How much of it the player can read depends on the journey.</summary>
    public PassportInfo Info => _info;
    /// <summary>The planets where somebody answered the question of the story, from the first to the last one.</summary>
    public IReadOnlyList<PlanetName> Answers => _answers;
    /// <summary>The one who asked has heard all answers. That is the end of the story.</summary>
    public bool IsStoryTold { get; private set; }
    /// <summary>The player sees how a new line of the story is written.</summary>
    public bool IsWriting { get; private set; }

    private void Awake()
    {
        Trips = _info.Trips.Where(trip => trip.CanBeMade).ToArray();
        if (Edition.IsDemo)
            return;

        var answers = Read(AnswersKey);
        // The story still has to begin, so the passport is new too
        if (answers.Length == 0)
            return;

        _answers.AddRange(answers.Where(answer => answer != Told).Select(Enum.Parse<PlanetName>));
        IsStoryTold = answers.Contains(Told);
        _seen.UnionWith(Read(PlacesKey));
        _visited.UnionWith(Read(TripsKey));
        // The player stopped there, and did not fly back to space
        _visited.UnionWith(_answers.Select(planet => planet.ToString()));
        // The story goes on after the last answer, also when there are stamps of later planets
        var last = Array.FindLastIndex(_info.Friends, friend => HasAnswer(friend.Planet.Name));
        _passed.UnionWith(_info.Friends.Take(last + 1).Select(friend => friend.Planet.Name));
    }

    private static string[] Read(string key) => PlayerPrefs.GetString(key).Split(Separator, StringSplitOptions.RemoveEmptyEntries);

    private static void Save(string key, IEnumerable<string> names)
    {
        if (Edition.IsDemo)
            return;

        PlayerPrefs.SetString(key, string.Join(Separator, names));
        PlayerPrefs.Save();
    }

    public bool HasMade(PassportTrip trip) => trip.Planets.Any(planet => HasVisited(planet.Name));

    public bool HasVisited(PlanetName planet) => _visited.Contains(planet.ToString());

    /// <summary>The story goes on without this planet: it is behind the player, with or without an answer.</summary>
    public bool HasPassed(PlanetName planet) => _passed.Contains(planet);

    /// <summary>The player stood at this place on a planet, or met who lives there.</summary>
    public bool HasSeen(LandmarkInfo place) => _seen.Contains(place.name);

    /// <summary>Who lives there answered the question of the story. On the first planet: they asked it.</summary>
    public bool HasAnswer(PlanetName planet) => _answers.Contains(planet);

    public bool HasAllAnswers => _info.Friends.All(friend => HasAnswer(friend.Planet.Name));

    /// <summary>
    /// Saves the trip at once. A player who stops before the guide could stamp it finds the stamp the next time.
    /// </summary>
    internal void Add(PlanetInfo planet)
    {
        _passed.Add(planet.Name);
        var trip = Trips.FirstOrDefault(trip => trip.Planets.Contains(planet));
        var isNew = trip != null && !HasMade(trip);
        if (!_visited.Add(planet.Name.ToString()))
            return;

        Save(TripsKey, _visited);
        if (!isNew)
            return;

        Waiting = trip;
        OnTripsChanged?.Invoke();
    }

    internal void Add(LandmarkInfo place)
    {
        if (_seen.Add(place.name))
            Save(PlacesKey, _seen);
    }

    internal void AddAnswer(PlanetName planet)
    {
        _answers.Add(planet);
        Write();
    }

    internal void FinishStory()
    {
        IsStoryTold = true;
        Write();
    }

    private void Write()
    {
        var lines = _answers.Select(planet => planet.ToString());
        Save(AnswersKey, IsStoryTold ? lines.Append(Told) : lines);
        IsWriting = true;
        OnAnswered?.Invoke();
    }

    internal void FinishWriting()
    {
        IsWriting = false;
        OnWritten?.Invoke();
    }

    internal void FinishStamp()
    {
        Waiting = null;
        OnStamped?.Invoke();
    }

    /// <summary>A new passport, for the next player.</summary>
    internal void Clear()
    {
        _visited.Clear();
        _passed.Clear();
        _seen.Clear();
        _answers.Clear();
        IsStoryTold = false;
        Waiting = null;
        IsWriting = false;
        OnTripsChanged?.Invoke();
    }
}
