using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The trips that the player has made, and what they heard on the way. There are a few passports, so more people can play, or
/// one of them can start from the beginning without losing anything. The player takes one of them at the kiosk. Everything is
/// saved at once, and goes on in the next session as soon as somebody has asked the question of the story. Not in the demo:
/// there everybody starts anew.
/// </summary>
public class PassportModel : MonoBehaviour
{
    [SerializeField]
    private PassportInfo _info;

    private readonly HashSet<string> _visited = new();
    private readonly HashSet<PlanetName> _passed = new();
    private readonly HashSet<string> _seen = new();
    private readonly HashSet<string> _opened = new();
    private readonly List<PlanetName> _answers = new();
    private SavedPassport[] _saved;
    /// <summary>Null as long as the player didn't say how old they are.</summary>
    private Audience? _audience;

    /// <summary>Another passport, or the same one but empty. Maybe it is also another player.</summary>
    public event Action OnTaken;
    /// <summary>The player made a new trip, or has another passport, so the pages have to be printed again.</summary>
    public event Action OnTripsChanged;
    /// <summary>The stamp of a new trip touches the paper.</summary>
    public event Action OnStamped;
    /// <summary>There is a new line in the story.</summary>
    public event Action OnAnswered;
    /// <summary>The player has seen that line.</summary>
    public event Action OnWritten;
    /// <summary>The player looks at a lesson for the first time.</summary>
    public event Action OnLessonOpened;
    /// <summary>The player said how old they are, for the first time or later in the settings.</summary>
    public event Action OnAudienceChosen;

    /// <summary>Which passport the player has, from 1.</summary>
    public int Number { get; private set; } = 1;
    /// <summary>There is something in it that the player would lose.</summary>
    public bool IsStarted => _answers.Count > 0;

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
    /// <summary>For whom the guide talks. For somebody who didn't say how old they are, as for kids.</summary>
    public Audience Audience => _audience ?? Audience.Kids;
    /// <summary>
    /// The player said how old they are, so nobody has to ask that. As long as the story still has to begin, the next one who
    /// opens this passport can be somebody else. Until they say something else, it stays as it was.
    /// </summary>
    public bool HasChosenAudience { get; private set; }
    /// <summary>What the player drew on a stone on Mercury. Empty when they never did.</summary>
    public string Drawing { get; private set; } = "";
    /// <summary>The player sees how a new line of the story is written.</summary>
    public bool IsWriting { get; private set; }
    /// <summary>
    /// The guide shows the player their first lesson: from the stamp of that trip until they know where to find it again.
    /// </summary>
    public bool IsFirstLesson { get; private set; }

    private void Awake()
    {
        Trips = _info.Trips.Where(trip => trip.CanBeMade).ToArray();
        _saved = Edition.IsDemo
            ? Enumerable.Range(0, PassportFiles.Count).Select(_ => new SavedPassport()).ToArray()
            : PassportFiles.ReadAll();
        Number = Edition.IsDemo ? 1 : PassportFiles.Chosen;
        Read(_saved[Number - 1]);
    }

    private void Read(SavedPassport saved)
    {
        Empty();
        if (Enum.TryParse<Audience>(saved.Audience, out var audience))
            _audience = audience;
        // The story still has to begin, so the passport is new too
        if (saved.Answers.Length == 0)
            return;

        HasChosenAudience = _audience != null;
        _answers.AddRange(PlanetsIn(saved));
        IsStoryTold = saved.IsStoryTold;
        Drawing = saved.Drawing;
        _seen.UnionWith(saved.Places);
        _opened.UnionWith(saved.Lessons);
        _visited.UnionWith(saved.Trips);
        // The player stopped there, and did not fly back to space
        _visited.UnionWith(_answers.Select(planet => planet.ToString()));
        // The story goes on after the last answer, also when there are stamps of later planets
        var last = Array.FindLastIndex(_info.Friends, friend => HasAnswer(friend.Planet.Name));
        _passed.UnionWith(_info.Friends.Take(last + 1).Select(friend => friend.Planet.Name));
    }

    /// <summary>Somebody can have changed the file, so a name that doesn't exist is left out.</summary>
    private static IEnumerable<PlanetName> PlanetsIn(SavedPassport saved)
    {
        return saved.Answers
            .Where(name => Enum.TryParse<PlanetName>(name, out _))
            .Select(Enum.Parse<PlanetName>)
            .Distinct();
    }

    private void Save()
    {
        var saved = _saved[Number - 1];
        saved.Trips = _visited.ToArray();
        saved.Places = _seen.ToArray();
        saved.Lessons = _opened.ToArray();
        saved.Answers = _answers.Select(planet => planet.ToString()).ToArray();
        saved.IsStoryTold = IsStoryTold;
        saved.Audience = _audience?.ToString() ?? "";
        saved.Drawing = Drawing;
        if (!Edition.IsDemo)
            PassportFiles.Write(Number, saved);
    }

    /// <summary>How many answers there are in one of the passports on the counter. 0 is a new one.</summary>
    public int CountAnswers(int number) => PlanetsIn(_saved[number - 1]).Count();

    public bool HasMade(PassportTrip trip) => trip.Planets.Any(planet => HasVisited(planet.Name));

    public bool HasVisited(PlanetName planet) => _visited.Contains(planet.ToString());

    /// <summary>The story goes on without this planet: it is behind the player, with or without an answer.</summary>
    public bool HasPassed(PlanetName planet) => _passed.Contains(planet);

    /// <summary>The player stood at this place on a planet, or met who lives there.</summary>
    public bool HasSeen(LandmarkInfo place) => _seen.Contains(place.name);

    /// <summary>Who lives there answered the question of the story. On the first planet: they asked it.</summary>
    public bool HasAnswer(PlanetName planet) => _answers.Contains(planet);

    /// <summary>What the guide can tell about a trip. Null when that is nothing, or when there is no stamp yet.</summary>
    public LessonInfo LessonOf(PassportTrip trip) => trip != Waiting && HasMade(trip) ? trip.Lesson : null;

    /// <summary>The same, as long as the player has not looked at it. On a page for two planets it is about the first one.</summary>
    public LessonInfo NewLessonOf(PlanetInfo planet)
    {
        var trip = Trips.FirstOrDefault(trip => trip.Planets[0] == planet);
        var lesson = trip == null ? null : LessonOf(trip);
        return lesson != null && !HasOpened(lesson) ? lesson : null;
    }

    public bool HasOpened(LessonInfo lesson) => _opened.Contains(lesson.name);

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

        Save();
        if (!isNew)
            return;

        Waiting = trip;
        OnTripsChanged?.Invoke();
    }

    internal void Add(LandmarkInfo place)
    {
        if (_seen.Add(place.name))
            Save();
    }

    internal void Open(LessonInfo lesson)
    {
        if (!_opened.Add(lesson.name))
            return;

        Save();
        OnLessonOpened?.Invoke();
    }

    /// <summary>Only for a player who has never seen a lesson, so all others are up to them.</summary>
    internal void StartFirstLesson() => IsFirstLesson = Waiting?.Lesson != null && _opened.Count == 0;

    internal void FinishFirstLesson() => IsFirstLesson = false;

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

    internal void ChooseAudience(Audience audience)
    {
        if (HasChosenAudience && _audience == audience)
            return;

        _audience = audience;
        HasChosenAudience = true;
        Save();
        OnAudienceChosen?.Invoke();
    }

    internal void KeepDrawing(string drawing)
    {
        Drawing = drawing;
        Save();
    }

    private void Write()
    {
        Save();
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

    /// <summary>The player goes on with another passport. The one that they had stays as it is.</summary>
    internal void Take(int number)
    {
        if (number == Number)
            return;

        Number = number;
        if (!Edition.IsDemo)
            PassportFiles.Chosen = number;
        Read(_saved[number - 1]);
        OnTripsChanged?.Invoke();
        OnTaken?.Invoke();
    }

    /// <summary>Everything in this passport is gone, and the journey starts from the beginning.</summary>
    internal void Clear()
    {
        Empty();
        Save();
        OnTripsChanged?.Invoke();
        OnTaken?.Invoke();
    }

    private void Empty()
    {
        _visited.Clear();
        _passed.Clear();
        _seen.Clear();
        _opened.Clear();
        _answers.Clear();
        IsStoryTold = false;
        _audience = null;
        HasChosenAudience = false;
        Drawing = "";
        Waiting = null;
        IsWriting = false;
        IsFirstLesson = false;
    }
}
