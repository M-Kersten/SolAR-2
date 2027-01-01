using System.Linq;
using UnityEngine;

/// <summary>
/// Finds out what the player has to do now. It looks at what is there at that moment, and not at what happened before, so
/// it is also right when the player does things in another order.
/// </summary>
public class HelpFinder
{
    /// <summary>Some landmarks are as wide as a valley. An arrow at the edge would point at nothing in particular.</summary>
    private const float InLandmark = .4f;
    /// <summary>In metres. Further away it belongs to a place where the player is not, such as the mug at base camp.</summary>
    private const float Reach = 10;

    // What there is to do right where the player stands, and the first one goes first
    private static readonly HelpStep[] StepsInStory = { HelpStep.TakeAntenna, HelpStep.TakeMug, HelpStep.CleanStone, HelpStep.ChooseStone };
    private static readonly HelpStep[] StepsAfterStory = { HelpStep.TrySight };

    private readonly BotModel _botModel = App.Get<BotModel>();
    private readonly HelpModel _helpModel = App.Get<HelpModel>();
    private readonly KioskModel _kioskModel = App.Get<KioskModel>();
    private readonly LandmarkModel _landmarkModel = App.Get<LandmarkModel>();
    private readonly MapGuide _map = new();
    private readonly MenuModel _menuModel = App.Get<MenuModel>();
    private readonly MinigameModel _minigameModel = App.Get<MinigameModel>();
    private readonly PassportModel _passportModel = App.Get<PassportModel>();
    private readonly PlacementModel _placementModel = App.Get<PlacementModel>();
    private readonly PlanetModel _planetModel = App.Get<PlanetModel>();
    private readonly PlayerRig _playerRig = App.Get<PlayerRig>();
    private readonly PlayerStateModel _playerStateModel = App.Get<PlayerStateModel>();
    private readonly TourModel _tourModel = App.Get<TourModel>();

    public HelpMoment Find()
    {
        var state = _playerStateModel.CurrentPlayerState;
        if (state == PlayerState.Intro)
            return Use(_kioskModel.IsGuideThere ? HelpStep.Explore : HelpStep.RingBell);

        // Somebody who reads is not waiting for help
        if (_menuModel.CurrentScreen is MenuScreen.Lesson or MenuScreen.NextTrip)
            return default;

        // The guide first puts a new stamp in the passport, or shows a lesson
        if (_menuModel.IsOpen)
            return _passportModel.Waiting == null && !_passportModel.IsFirstLesson ? Use(HelpStep.ClosePassport) : default;

        return state switch
        {
            PlayerState.Placing => FindWhilePlacing(),
            PlayerState.Space => FindInSpace(),
            _ => FindOnPlanet()
        };
    }

    private HelpMoment FindWhilePlacing()
    {
        // The planets come by themselves
        if (_placementModel.IsBirth)
            return default;

        if (_botModel.IsAsking)
            return Use(HelpStep.PlaceSun);

        // Right after the player let go of the sun, the robot is still going to ask something
        return _placementModel.HasBeenGrabbed ? default : Use(HelpStep.GrabSun);
    }

    private HelpMoment FindInSpace()
    {
        var next = _tourModel.NextStop?.Planet;
        if (next == null)
            return default;

        if (_planetModel.Visited != null)
            return Use(_planetModel.CurrentPlanetInfo == next ? HelpStep.Land : HelpStep.LeavePoster, _planetModel.CurrentPlanetInfo);

        return new HelpMoment(HelpStep.ChoosePlanet, next, new HelpTarget(_planetModel.ViewOf(next).Target, Vector2.up));
    }

    private HelpMoment FindOnPlanet()
    {
        if (_landmarkModel.IsSailing)
            return default;

        if (_botModel.CurrentBotState == BotState.OfferThing)
            return Use(HelpStep.TakeThing);

        if (_landmarkModel.Invited != null || _botModel.IsFlightOffered)
            return Use(HelpStep.SayYes, _landmarkModel.Invited);

        // The player doesn't have to do anything else as long as they stand hand in hand
        if (_botModel.IsHandAsked)
            return _botModel.IsHoldingHands ? default : Use(HelpStep.SayYes, _landmarkModel.Current);

        if (_minigameModel.IsTellingStory)
            return _minigameModel.IsStampAsked ? Use(HelpStep.StampGuidePassport) : default;

        // The game itself tells what to do, also when the player plays it again
        if (_minigameModel.HidesLandmarks || _playerRig.HasBusyHands)
            return default;

        foreach (var step in _minigameModel.IsComplete ? StepsAfterStory : StepsInStory)
        {
            var targets = _helpModel.TargetsFor(step).Where(IsWithinReach).ToArray();
            if (targets.Length > 0)
                return new HelpMoment(step, null, targets);
        }

        if (_minigameModel.IsComplete)
            return Use(HelpStep.BackToSpace, _planetModel.CurrentPlanetInfo);

        var place = _map.NextPlace;
        if (place == null)
            return default;

        var side = Vector2.up * (place.IsNearby ? 1 : InLandmark);
        return new HelpMoment(HelpStep.GoToLandmark, place, new HelpTarget(place.Target, side));
    }

    private bool IsWithinReach(HelpTarget target)
    {
        return target.Bounds.SqrDistance(_playerRig.Camera.transform.position) < Reach * Reach;
    }

    /// <summary>When it can't be used, somebody still talks or moves, and the player can wait.</summary>
    private HelpMoment Use(HelpStep step, Object about = null)
    {
        var targets = _helpModel.TargetsFor(step);
        return targets.Length > 0 ? new HelpMoment(step, about, targets) : default;
    }
}
