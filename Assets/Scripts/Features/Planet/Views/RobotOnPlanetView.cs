using System.Collections.Generic;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// Where the robot is on a planet: this object is its place. Most of the time that is beside the player, out of the way of
/// everything that they can point at. When it asks if they want to go somewhere it comes so close that they can take its
/// hand, and points at the place. Listens to a landing after the signpost, because it stays clear of it.
/// </summary>
[DefaultExecutionOrder(10)]
public class RobotOnPlanetView : MonoBehaviour
{
    // From the eyes of the player to the middle of the robot, in metres
    private const float Distance = 1.05f;
    private const float BelowEyes = .15f;
    private const float AskingDistance = .73f;
    private const float AskingBelowEyes = .06f;

    // All angles are in degrees. This one is beside what the player looks at
    private const float Angle = 24;
    /// <summary>When there are landmarks on all sides it goes further aside, step by step.</summary>
    private const float AngleStep = 5;
    private const float FurthestAngle = 64;
    private const float AngleBesideNeighbor = 28;
    private const float AngleBesideGoal = 27;
    // Between the robot and a landmark. It stops the beam from a hand, and a hand is far beside the eyes
    private const float RoomForBeam = 27;
    // Between the robot and the signpost, or one is in front of the other
    private const float EnoughRoom = 26;

    // What it points at when it asks to fly back to space, in metres from the robot. A bit outwards, past its own head
    private const float SkyHeight = 2.2f;
    private const float SkyAside = 1.5f;

    // Less than this is not worth a flight: the head of the player is never quite still
    private const float SmallestFlight = .25f;
    private const float ShortestFlight = .9f;
    private const float LongestFlight = 1.8f;
    // Around the signpost, which may stand between here and there
    private const float Detour = .35f;
    /// <summary>It goes down a bit on its way, more when it goes far, and so it passes under what the player looks at. In metres</summary>
    private const float LowestArc = -.14f;
    /// <summary>When it has to pass what the player looks at, it goes well below that.</summary>
    private const float LowestCrossing = -.36f;
    private const float FarFlight = 1.4f;
    /// <summary>The robot follows this place with a spring, so it is there this much later. In seconds</summary>
    private const float TimeBehind = .3f;
    /// <summary>When it is already there: time for the player to hear what it is about.</summary>
    private const float AskingDelay = .8f;

    [SerializeField, Tooltip("Stands closer to the player than a landmark, so the robot stays clear of it")]
    private Transform _signpost;

    [SerializeField, Tooltip("What it points at when it asks to fly back to space")]
    private Transform _sky;

    private BotController _botController;
    private BotModel _botModel;
    private LandmarkModel _landmarkModel;
    private MinigameModel _minigameModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private Vector3 _placeBesidePlayer;
    private bool _hasPlaceInGame;
    private Tween _flight;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameModel = App.Get<MinigameModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += Land;
        _landmarkModel.OnArrived += Arrive;
        _landmarkModel.OnSetSail += SetSail;
        _landmarkModel.OnDocked += Dock;
        _landmarkModel.OnMet += FloatBesideNeighbor;
        _landmarkModel.OnInvitedChanged += UpdateQuestion;
        _botModel.OnFlightOfferedChanged += UpdateQuestion;
        _botModel.OnHandAskedChanged += UpdateQuestion;
        _botModel.OnThingOfferedChanged += UpdateQuestion;
        _botModel.OnShowedWay += PointOut;
        _minigameModel.OnToldLine += ComeBack;
        _minigameModel.OnRobotMoved += FlyToOwnPlace;
        _minigameModel.OnEnded += LeavePlaceInGame;
        _playerStateModel.OnStateChanged += LeavePlanet;
    }

    private void OnDestroy()
    {
        _planetModel.OnLanded -= Land;
        _landmarkModel.OnArrived -= Arrive;
        _landmarkModel.OnSetSail -= SetSail;
        _landmarkModel.OnDocked -= Dock;
        _landmarkModel.OnMet -= FloatBesideNeighbor;
        _landmarkModel.OnInvitedChanged -= UpdateQuestion;
        _botModel.OnFlightOfferedChanged -= UpdateQuestion;
        _botModel.OnHandAskedChanged -= UpdateQuestion;
        _botModel.OnThingOfferedChanged -= UpdateQuestion;
        _botModel.OnShowedWay -= PointOut;
        _minigameModel.OnToldLine -= ComeBack;
        _minigameModel.OnRobotMoved -= FlyToOwnPlace;
        _minigameModel.OnEnded -= LeavePlaceInGame;
        _playerStateModel.OnStateChanged -= LeavePlanet;
    }

    // --- Beside the player ---

    private void Land() => StandBeside(_playerRig.FlatForward);

    private void Arrive() => StandBeside(_playerRig.FlatDirectionTo(_landmarkModel.Current.Sight));

    /// <summary>It is dark, so the robot can already be there.</summary>
    private void StandBeside(Vector3 ahead)
    {
        _flight.Kill();
        _placeBesidePlayer = FindPlaceBesidePlayer(ahead);
        transform.position = _placeBesidePlayer;
        _botController.WaitOnSurface(transform);
    }

    /// <summary>The robot stays where it is until there is something to see.</summary>
    private void SetSail(LandmarkView destination)
    {
        _flight.Kill();
        _botController.WaitOnSurface(transform);
    }

    private void Dock()
    {
        _placeBesidePlayer = FindPlaceBesidePlayer(_playerRig.FlatDirectionTo(_landmarkModel.Current.Middle));
        FlyTo(_placeBesidePlayer);
    }

    /// <summary>Somebody almost straight ahead is already next to the robot, and then the signpost is at their other side.</summary>
    private void FloatBesideNeighbor(LandmarkView neighbor)
    {
        var place = _playerRig.Toward(neighbor.Middle, Distance, BelowEyes, AngleBesideNeighbor).position;
        if (AngleToSignpost(_playerRig.FlatDirectionTo(place)) > EnoughRoom)
            FlyTo(place);
    }

    /// <summary>During a game it only talks about the game, and it may still be next to something that it told about before.</summary>
    private void ComeBack(MinigameInfo game, string line)
    {
        if (_landmarkModel.Invited == null && !_botModel.IsFlightOffered && !_botModel.IsHandAsked && _botModel.Thing == null)
            FlyToOwnPlace();
    }

    /// <summary>In some games that is another place, because it would be in front of what the player looks for.</summary>
    private void FlyToOwnPlace()
    {
        var angle = AngleInGame;
        _hasPlaceInGame = angle != 0;
        FlyTo(_hasPlaceInGame
            ? PlaceAt(TurnAside(_playerRig.FlatDirectionTo(_landmarkModel.Current.Sight), angle), Distance, BelowEyes)
            : _placeBesidePlayer);
    }

    private float AngleInGame => _minigameModel.Current != null ? _minigameModel.RobotAngle : 0;

    /// <summary>There it can be in front of what the player can point at again.</summary>
    private void LeavePlaceInGame()
    {
        if (_hasPlaceInGame)
            UpdateQuestion();
    }

    private void LeavePlanet(PlayerState state) => _flight.Kill();

    /// <summary>The player can point at every landmark, without the robot in between.</summary>
    private Vector3 FindPlaceBesidePlayer(Vector3 ahead)
    {
        var angle = AnglesBesidePlayer()
            .Where(angle => RoomBetweenLandmarks(TurnAside(ahead, angle)) >= RoomForBeam)
            .Where(angle => AngleToSignpost(TurnAside(ahead, angle)) >= EnoughRoom)
            .DefaultIfEmpty(-Angle)
            .First();
        return PlaceAt(TurnAside(ahead, angle), Distance, BelowEyes);
    }

    /// <summary>First on the left: the signpost is usually on the right.</summary>
    private static IEnumerable<float> AnglesBesidePlayer()
    {
        for (var angle = Angle; angle <= FurthestAngle; angle += AngleStep)
            yield return -angle;
        for (var angle = Angle; angle <= FurthestAngle; angle += AngleStep)
            yield return angle;
    }

    // --- Asking ---

    /// <summary>The robot asks something else now, or nothing any more.</summary>
    private void UpdateQuestion()
    {
        if (_playerStateModel.CurrentPlayerState != PlayerState.Surface)
            return;

        if (_landmarkModel.IsSailing)
        {
            ComeForHand();
            return;
        }

        if (_landmarkModel.Invited != null || _botModel.IsFlightOffered)
        {
            PointOut(_landmarkModel.Invited, _botController.WaitForYes);
            return;
        }

        // Hand in hand they look at the place where they are, and what the robot gives is for that place too
        if (_botModel.IsHandAsked || _botModel.Thing != null)
        {
            PointOut(_landmarkModel.Current, _botController.WaitForYes);
            return;
        }

        _botController.WaitOnSurface(transform);
        FlyToOwnPlace();
    }

    /// <summary>On the way there is nothing to point at. So it comes to where the player looks, on the side where it already is.</summary>
    private void ComeForHand()
    {
        if (_botModel.IsHandAsked)
        {
            var side = Mathf.Sign(Vector3.SignedAngle(_playerRig.FlatForward, _playerRig.FlatDirectionTo(transform.position), Vector3.up));
            FlyTo(PlaceAt(TurnAside(_playerRig.FlatForward, side * Angle), AskingDistance, AskingBelowEyes), _botController.WaitForYes);
        }
        else if (_botModel.CurrentBotState is BotState.OfferHand or BotState.HoldHand)
            _botController.WaitOnSurface(transform);
    }

    private void PointOut(LandmarkView goal) => PointOut(goal, null);

    /// <param name="goal">Null when the way goes back to space</param>
    private void PointOut(LandmarkView goal, TweenCallback onArrived)
    {
        var ahead = goal != null ? _playerRig.FlatDirectionTo(goal.Middle) : _playerRig.FlatForward;
        var angle = ChooseSide(ahead, goal != null ? AngleBesideGoal : Angle, goal);
        var isOnTheLeft = angle < 0;

        // The robot faces the player, so its left hand is on their right
        if (goal != null)
            _botController.PointOut(transform, goal.Target.transform, isOnTheLeft ? BotHand.Left : BotHand.Right);
        else
        {
            _sky.localPosition = SkyHeight * Vector3.up + SkyAside * TurnAside(ahead, isOnTheLeft ? -90 : 90);
            _botController.PointOut(transform, _sky, isOnTheLeft ? BotHand.Right : BotHand.Left);
        }

        FlyTo(PlaceAt(TurnAside(ahead, angle), AskingDistance, AskingBelowEyes), onArrived);
    }

    /// <summary>Beside the goal, where nothing else is in the way. On both sides? Then where the player already looks.</summary>
    private float ChooseSide(Vector3 ahead, float angle, LandmarkView goal)
    {
        // It stays on the same side as during the rest of the game
        if (AngleInGame != 0)
            return Mathf.Sign(AngleInGame) * angle;

        return new[] { -angle, angle }
            .OrderByDescending(side => Mathf.Min(EnoughRoom, RoomAround(TurnAside(ahead, side), goal)))
            .ThenBy(side => Vector3.Angle(TurnAside(ahead, side), _playerRig.FlatForward))
            .First();
    }

    // --- Room ---

    private static Vector3 TurnAside(Vector3 ahead, float angle) => Quaternion.AngleAxis(angle, Vector3.up) * ahead;

    private Vector3 PlaceAt(Vector3 direction, float distance, float belowEyes)
    {
        return _playerRig.Camera.transform.position + direction * distance + Vector3.down * belowEyes;
    }

    private float AngleToSignpost(Vector3 direction) => Vector3.Angle(direction, _playerRig.FlatDirectionTo(_signpost.position));

    private float RoomBetweenLandmarks(Vector3 direction, LandmarkView ignored = null)
    {
        return _landmarkModel.All
            .Where(landmark => landmark != ignored && landmark != _landmarkModel.Current)
            .Select(landmark => Vector3.Angle(direction, landmark.Middle - _playerRig.Camera.transform.position))
            .DefaultIfEmpty(180)
            .Min();
    }

    private float RoomAround(Vector3 direction, LandmarkView goal)
    {
        return Mathf.Min(AngleToSignpost(direction), RoomBetweenLandmarks(direction, goal));
    }

    // --- Flying ---

    /// <summary>Goes around the player: a straight line to something behind them would go through their head.</summary>
    private void FlyTo(Vector3 place, TweenCallback onArrived = null)
    {
        _flight.Kill();
        if (Vector3.Distance(transform.position, place) < SmallestFlight)
        {
            if (onArrived != null)
                _flight = DOVirtual.DelayedCall(AskingDelay, onArrived).SetLink(gameObject);
            return;
        }

        var eyes = _playerRig.Camera.transform.position;
        var start = transform.position - eyes;
        var end = place - eyes;
        var startAngle = Mathf.Atan2(start.x, start.z) * Mathf.Rad2Deg;
        var turn = Mathf.DeltaAngle(startAngle, Mathf.Atan2(end.x, end.z) * Mathf.Rad2Deg);
        var startDistance = new Vector2(start.x, start.z).magnitude;
        var endDistance = new Vector2(end.x, end.z).magnitude;
        // The further it has to go, the wider it goes around
        var detour = Detour * Mathf.InverseLerp(0, 90, Mathf.Abs(turn));
        var arc = LowestArc * Mathf.InverseLerp(0, FarFlight, Vector3.Distance(transform.position, place));
        // Somebody may be talking right there, where the player looks now
        var ahead = _playerRig.Camera.transform.forward;
        var look = Mathf.DeltaAngle(startAngle, Mathf.Atan2(ahead.x, ahead.z) * Mathf.Rad2Deg);
        if (look * turn > 0 && Mathf.Abs(look) < Mathf.Abs(turn))
            arc = LowestCrossing;

        var duration = Mathf.Lerp(ShortestFlight, LongestFlight, Mathf.Abs(turn) / 180) - TimeBehind;
        var way = DOVirtual.Float(0, 1, duration, time =>
        {
            var halfway = Mathf.Sin(time * Mathf.PI);
            var distance = Mathf.Lerp(startDistance, endDistance, time) + detour * halfway;
            var offset = new Vector3(0, Mathf.Lerp(start.y, end.y, time) + arc * halfway, distance);
            transform.position = eyes + Quaternion.AngleAxis(startAngle + turn * time, Vector3.up) * offset;
        }).SetEase(Ease.InOutSine);
        _flight = DOTween.Sequence().Append(way).AppendInterval(TimeBehind).OnComplete(onArrived).SetLink(gameObject);
    }
}
