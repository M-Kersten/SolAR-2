using System;
using System.Linq;
using UnityEngine;

/// <summary>
/// Knows where the player goes next on a planet, and in which direction that is. Looks things up at the moment that somebody
/// asks, so it has nothing to keep up to date.
/// </summary>
public class MapGuide
{
    // To both sides, in degrees
    private const float Ahead = 30;
    private const float Behind = 135;

    private readonly LandmarkModel _landmarkModel = App.Get<LandmarkModel>();
    private readonly MinigameModel _minigameModel = App.Get<MinigameModel>();
    private readonly PassportModel _passportModel = App.Get<PassportModel>();
    private readonly PlanetModel _planetModel = App.Get<PlanetModel>();
    private readonly PlayerRig _playerRig = App.Get<PlayerRig>();
    private readonly PlayerStateModel _playerStateModel = App.Get<PlayerStateModel>();
    private readonly TourModel _tourModel = App.Get<TourModel>();

    /// <summary>The planet that the player stands on. Null in space and at home.</summary>
    public PlanetInfo Here => _playerStateModel.CurrentPlayerState == PlayerState.Surface ? _planetModel.CurrentPlanetInfo : null;

    /// <summary>
    /// The way to who lives on this planet: where the player has not been since they landed, first who is right next to them.
    /// Null when the story is over here, or when somebody is still hiding.
    /// </summary>
    public LandmarkView NextPlace
    {
        get
        {
            var goals = Goals;
            var places = _landmarkModel.All.Where(place => place != _landmarkModel.Current).ToArray();
            var next = places
                .Where(place => goals.Contains(place.Info))
                .OrderByDescending(place => place.IsNearby)
                .FirstOrDefault();
            if (next != null || goals.Length == 0 || IsSomebodyHiding)
                return next;

            // The lookout deck can't sail everywhere from here, so the way to the rest goes past a place that they know.
            // Where the player walks, that is as far as they came: the next place opens there
            var known = places.Where(place => !place.IsNearby && !place.Info.IsDetour).ToArray();
            var sailsTo = known.FirstOrDefault(place => place.Info.IsPaintedStop);
            var isAside = _landmarkModel.IsAtBaseCamp || _landmarkModel.Current.Info.IsDetour;
            if (sailsTo != null || !isAside)
                return sailsTo;

            // From some places on the side the deck only sails to another one of those
            var last = known.LastOrDefault();
            return last != null ? last : places.FirstOrDefault(place => !place.IsNearby && place.Info.IsPaintedStop);
        }
    }

    /// <summary>The story is over here, so the player can fly on.</summary>
    public bool IsDone => _minigameModel.IsComplete && Goals.Length == 0;

    /// <summary>There is nothing left to see on this planet, also not on the side.</summary>
    public bool HasSeenAll => Here.LandmarkInfos.All(_passportModel.HasSeen);

    /// <summary>There is a place on the side that the player can see from here, and has not been to.</summary>
    public bool HasMoreInSight => _landmarkModel.All.Any(place => place.Info.IsDetour && !_passportModel.HasSeen(place.Info));

    /// <summary>Somebody shows up right here when the player does what there is to do. So they don't have to go anywhere.</summary>
    private bool IsSomebodyHiding
    {
        get
        {
            var here = _landmarkModel.Current;
            return here != null && Goals.Any(goal => goal.TurnsUpAt == here.Info);
        }
    }

    /// <summary>What the player still has to see on this planet. First the story, also when they come back later.</summary>
    private LandmarkInfo[] Goals
    {
        get
        {
            if (!_minigameModel.IsComplete)
                return Here.LandmarkInfos.Where(info => !info.IsDetour && !_landmarkModel.HasVisited(info)).ToArray();

            // After that a player who looks around by themselves gets the way to the rest. The demo has no time for that
            var isLookingAround = !_tourModel.IsDemo && _landmarkModel.Current != null && _landmarkModel.Current.Info.IsDetour;
            return isLookingAround
                ? Here.LandmarkInfos.Where(info => info.IsDetour && !_passportModel.HasSeen(info)).ToArray()
                : Array.Empty<LandmarkInfo>();
        }
    }

    /// <summary>In degrees to the right of where the map points.</summary>
    public float DirectionTo(Vector3 target, Vector3 ahead) => Vector3.SignedAngle(ahead, _playerRig.FlatDirectionTo(target), Vector3.up);

    /// <param name="ahead">Where the top of the map points</param>
    public MapAdvice Advise(Vector3 ahead)
    {
        if (_landmarkModel.IsSailing)
            return new MapAdvice
            {
                Title = Translation.Of("Hold on!"),
                FirstLine = Translation.Of("We are sailing"),
                SecondLine = Translation.Of("to a new place."),
                Symbol = MapSymbol.Cloud
            };

        var place = NextPlace;
        if (place != null)
            return PointAt(place.Info.Name, DirectionTo(place.Middle, ahead));

        if (IsSomebodyHiding)
            return new MapAdvice
            {
                Title = Translation.Of("Look around!"),
                FirstLine = Translation.Of("Somebody is near."),
                SecondLine = Translation.Of("Find out who!"),
                Symbol = MapSymbol.Sun
            };

        if (!_minigameModel.IsComplete)
            return new MapAdvice
            {
                Title = Translation.Of("Look around!"),
                FirstLine = Translation.Of("Help who you met."),
                SecondLine = Translation.Of("Then you can go on."),
                Symbol = MapSymbol.Sun
            };

        var canStay = HasMoreInSight;
        return new MapAdvice
        {
            Title = Translation.Of("{0} is done!", Translation.Of(Here.Name.ToString())),
            FirstLine = Translation.Of(canStay ? "Look around, or" : "Press \"To space\""),
            SecondLine = Translation.Of(canStay ? "press \"To space\"." : "for the next trip."),
            Symbol = MapSymbol.Check
        };
    }

    private static MapAdvice PointAt(string name, float direction) => new()
    {
        Title = Translation.Of("Next: {0}", Translation.Of(name)),
        FirstLine = Translation.Of(Mathf.Abs(direction) switch
        {
            <= Ahead => "Look ahead",
            >= Behind => "Look behind you",
            _ => direction < 0 ? "Look to your left" : "Look to your right"
        }),
        SecondLine = Translation.Of("and point at it."),
        Symbol = MapSymbol.Arrow,
        Direction = direction
    };
}
