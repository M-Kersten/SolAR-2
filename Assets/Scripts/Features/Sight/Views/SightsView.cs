using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The places on the side of a planet, that make the player look around. They have nothing to do with the story of the trip:
/// the player only comes because they want to know what it is.
/// </summary>
public class SightsView : MonoBehaviour
{
    // The last part of the names of the lines, in the settings of the game
    private const string FactMoment = "Fact";
    private const string ExplorerLine = "Explorer";

    // The robot first says where the player is
    private const float WelcomeTime = 2.6f;
    private const float ReadingTime = 5.2f;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("When a lookout deck sails to them: all the places on the side. They are not here before the deck is")]
    private LandmarkInfo[] _sailedPlaces = { };

    /// <summary>A place that the deck leaves is gone, and what the player did there with it.</summary>
    private readonly HashSet<LandmarkInfo> _seen = new();

    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private SightView[] _sights = { };
    private Coroutine _visit;
    private bool _isChosen;
    private bool _isExplorer;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();

        _landmarkModel.OnTravelled += Leave;
        _landmarkModel.OnArrived += Arrive;
        _landmarkModel.OnSetSail += SetSail;
        _landmarkModel.OnDocked += Dock;
        FindSights();
    }

    private void OnDestroy()
    {
        _landmarkModel.OnTravelled -= Leave;
        _landmarkModel.OnArrived -= Arrive;
        _landmarkModel.OnSetSail -= SetSail;
        _landmarkModel.OnDocked -= Dock;
    }

    private void FindSights()
    {
        var known = _sights;
        _sights = GetComponentsInChildren<SightView>(true);
        foreach (var sight in _sights.Except(known))
        {
            sight.OnChosen += () => _isChosen = true;
            sight.OnRemark += moment => _minigameController.Tell(_game, LineOf(sight, moment));
        }
    }

    /// <summary>It is dark now, so everything can jump back to its place.</summary>
    private void Leave(Vector3 ground)
    {
        EndVisit();
        foreach (var sight in _sights)
            sight.Restore();
    }

    /// <summary>The player still sees everything until the clouds are closed, so nothing jumps back.</summary>
    private void SetSail(LandmarkView destination)
    {
        EndVisit();
        foreach (var sight in _sights)
            sight.Withdraw();
    }

    private void Dock()
    {
        FindSights();
        Arrive();
    }

    private void EndVisit()
    {
        if (_visit != null)
            StopCoroutine(_visit);

        _visit = null;
        _isChosen = false;
    }

    private void Arrive()
    {
        var here = _landmarkModel.Current;
        // Some spots have no landmark, because the player never comes back there
        var sight = here != null ? _sights.FirstOrDefault(sight => sight.Stop.Landmark == here) : null;
        if (sight != null)
            _visit = StartCoroutine(Visit(sight));
    }

    private IEnumerator Visit(SightView sight)
    {
        yield return new WaitForSeconds(WelcomeTime);
        var hasPlayed = false;
        yield return Play(sight, _ => hasPlayed && sight.IsFinished && !_minigameController.IsVoiceHeard, () => hasPlayed = true);
        foreach (var line in LinesFor(sight))
        {
            _minigameController.Tell(_game, line);
            yield return Play(sight, waited => waited >= ReadingTime && !_minigameController.IsVoiceHeard);
        }

        yield return Play(sight, _ => false);
    }

    /// <summary>The player can point at it as often as they like, until it is enough.</summary>
    /// <param name="isEnough">Gets the seconds in which the player did nothing</param>
    private IEnumerator Play(SightView sight, Func<float, bool> isEnough, Action onPlayed = null)
    {
        for (var waited = 0f; !isEnough(waited); waited += Time.deltaTime)
        {
            // Not in the middle of a question of the robot
            if (_landmarkModel.Invited != null)
                sight.Withdraw();
            else
                sight.Offer();

            yield return null;
            if (!_isChosen)
                continue;

            _isChosen = false;
            _seen.Add(_landmarkModel.Current.Info);
            yield return sight.Show();
            onPlayed?.Invoke();
            waited = 0;
        }
    }

    private IEnumerable<string> LinesFor(SightView sight)
    {
        yield return LineOf(sight, FactMoment);
        yield return LineOf(sight, sight.SecondMoment);
        if (_isExplorer || !_sights.All(other => other.IsSeen) || !_sailedPlaces.All(_seen.Contains))
            yield break;

        _isExplorer = true;
        yield return ExplorerLine;
    }

    private static string LineOf(SightView sight, string moment) => $"{sight.Stop.Name}_{moment}";
}
