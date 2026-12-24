using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// What the robot tells on a planet, on the screen that rolls out of its backpack (see <see cref="RollOutScreen"/>), and
/// where it is with that screen. When the player points at a landmark, the robot rolls up the screen, floats that way and
/// asks if they want to go there. Two keys under the screen are the answer.
/// </summary>
public class RobotSignView : MonoBehaviour
{
    private const float Distance = 1.05f;
    // Further away, so it is clear where the robot wants to go, but close enough to read the screen
    private const float InvitationDistance = 1.6f;
    // To the middle of the robot and its screen together. Next to the player the robot is on the outside, so the words are
    // closer to what the player looks at.
    private const float Angle = -30;
    // The robot is between the landmark and its screen, and points at the landmark
    private const float AngleBesideLandmark = 20;
    // Between the middle of the robot with its screen and the middle of the signpost or somebody nearby, or one is in front
    // of the other
    private const float EnoughRoom = 26;
    private const float MiddleBelowEyes = .05f;
    // The signpost is at the left of somebody the player meets, so the robot comes to stand at their other side
    private const float AngleBesideNeighbor = 31;
    // Less than this is not worth a flight: the head of the player is never quite still
    private const float SmallestFlight = .3f;

    private const float ShortestFlight = .9f;
    private const float LongestFlight = 1.8f;
    // The robot first rolls up the screen, at least for the most part, and rolls it out again just before it is there
    private const float PackDuration = .28f;
    private const float RollOutMoment = .8f;
    // Around the signpost, which may stand between here and there
    private const float Detour = .35f;
    private const float KeysDuration = .26f;
    // The box with keys folds out from behind the screen
    private const float FoldedAngle = -80;
    /// <summary>Time to read the welcome first.</summary>
    private const float HintDelay = 7;
    /// <summary>Time to look at a neighbor or at the view, before the robot talks about something else.</summary>
    private const float LongHintDelay = 16;

    [SerializeField]
    private RollOutScreen _screen;

    [SerializeField, Tooltip("Stands closer to the player than a landmark, so the robot stays clear of it")]
    private Transform _signpost;

    [SerializeField, Tooltip("The box with the keys. It turns around the edge of the screen that it hangs from")]
    private Transform _keys;

    [SerializeField]
    private MachineKey _goKey;

    [SerializeField]
    private MachineKey _stayKey;

    [SerializeField]
    private PropWords _goWords;

    [SerializeField]
    private PropWords _stayWords;

    private BotController _botController;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private Vector3 _placeBesidePlayer;
    /// <summary>The robot is where it wants to tell something, or almost.</summary>
    private bool _isHere;
    private bool _isScreenToTheLeft;
    /// <summary>From 0 to 1: how much the screen is on the left of the robot.</summary>
    private float _side;
    private Tween _flight;
    private Tween _hint;
    /// <summary>The robot hovers near the landmark and waits for an answer.</summary>
    private bool _isAsking;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += WelcomeToPlanet;
        _landmarkModel.OnInvitedChanged += UpdateInvitation;
        _landmarkModel.OnArrived += WelcomeToLandmark;
        _landmarkModel.OnMet += WelcomeToNeighbor;
        _landmarkModel.OnSetSail += HoldOn;
        _landmarkModel.OnDocked += WelcomeToStop;
        _playerStateModel.OnStateChanged += PutAway;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _screen.OnRolledOut += Ask;
        _goKey.OnPressed += _landmarkController.Travel;
        _stayKey.OnPressed += _landmarkController.Decline;
    }

    private void Start() => PutAway();

    private void OnDestroy()
    {
        _planetModel.OnLanded -= WelcomeToPlanet;
        _landmarkModel.OnInvitedChanged -= UpdateInvitation;
        _landmarkModel.OnArrived -= WelcomeToLandmark;
        _landmarkModel.OnMet -= WelcomeToNeighbor;
        _landmarkModel.OnSetSail -= HoldOn;
        _landmarkModel.OnDocked -= WelcomeToStop;
        _playerStateModel.OnStateChanged -= PutAway;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void WelcomeToPlanet()
    {
        StandBeside(_playerRig.FlatForward);
        // The player can land a second time on a deck that has sailed away, after a recenter
        _screen.Show(_landmarkModel.IsAtBaseCamp ? _planetModel.CurrentPlanetInfo : _landmarkModel.Current.Info);
        // Some places have nothing to travel to, and nobody to meet
        if (_landmarkModel.All.Length > 0)
            WaitForHint(HintDelay, ShowHint);
    }

    private void WaitForHint(float delay, TweenCallback hint)
    {
        _hint.Kill();
        _hint = DOVirtual.DelayedCall(delay, hint, false).SetLink(gameObject);
    }

    private void ShowHint()
    {
        var neighbor = _landmarkModel.All.FirstOrDefault(landmark => landmark.IsNearby);
        if (neighbor == null)
        {
            ShowFarHint();
            return;
        }

        _screen.Show("invitation", neighbor.Info);
        if (HasTrips)
            WaitForHint(LongHintDelay, ShowFarHint);
    }

    private void ShowFarHint()
    {
        _screen.Show("hint");
        // It may still be next to the neighbor, in front of something to travel to
        if (Vector3.Distance(transform.position, _placeBesidePlayer) > SmallestFlight)
            FlyTo(_placeBesidePlayer);
    }

    private bool HasTrips => _landmarkModel.All.Any(landmark => !landmark.IsNearby && landmark != _landmarkModel.Current);

    /// <summary>The player looks at the neighbor, so what the robot tells about it has to be there too.</summary>
    private void WelcomeToNeighbor(LandmarkView landmark)
    {
        _hint.Kill();
        _screen.Show(landmark.Info);
        var place = _playerRig.Toward(landmark.Middle, Distance, MiddleBelowEyes, AngleBesideNeighbor).position;
        if (Vector3.Distance(transform.position, place) > SmallestFlight)
            FlyTo(place);
        if (HasTrips)
            WaitForHint(LongHintDelay, ShowFarHint);
    }

    /// <summary>The deck sails. The robot stays where it is until there is something to see.</summary>
    private void HoldOn(LandmarkView destination)
    {
        _hint.Kill();
        SetAsking(false);
        HideKeys();
        _screen.Show("sail");
        _botController.WaitOnSurface(_screen.RobotSpot);
    }

    private void WelcomeToStop()
    {
        var view = _landmarkModel.Current;
        _placeBesidePlayer = _playerRig.Beside(_playerRig.FlatDirectionTo(view.Middle), Distance, MiddleBelowEyes, Angle).position;
        _screen.Show(view.Info);
        FlyTo(_placeBesidePlayer);
        if (HasTrips)
            WaitForHint(LongHintDelay, ShowHint);
    }

    private void WelcomeToLandmark()
    {
        var landmark = _landmarkModel.Current;
        StandBeside(_playerRig.FlatDirectionTo(landmark.Middle));
        _screen.Show(landmark.Info);
    }

    private void StandBeside(Vector3 ahead)
    {
        PutAway();
        _placeBesidePlayer = _playerRig.Beside(ahead, Distance, MiddleBelowEyes, Angle).position;
        transform.position = _placeBesidePlayer;
        transform.FacePlayerUpright(_playerRig.Camera);
        _side = 0;
        _screen.PlaceRobot(_side);
        _isScreenToTheLeft = false;
        _isHere = true;
        UpdateScreen();
        _botController.WaitOnSurface(_screen.RobotSpot);
    }

    private void UpdateInvitation()
    {
        // When the player leaves the planet, PutAway takes care of the screen
        if (_playerStateModel.CurrentPlayerState != PlayerState.Surface)
            return;

        _hint.Kill();
        SetAsking(false);
        var landmark = _landmarkModel.Invited;
        if (landmark != null)
        {
            _screen.Show("invitation", landmark.Info);
            var left = PlaceBeside(landmark, -AngleBesideLandmark);
            var right = PlaceBeside(landmark, AngleBesideLandmark);
            var isOnTheLeft = RoomAround(left, landmark) > Mathf.Min(EnoughRoom, RoomAround(right, landmark));
            FlyTo(isOnTheLeft ? left : right, isOnTheLeft);
            _botController.OfferTrip(_screen.RobotSpot, isOnTheLeft ? BotHand.Left : BotHand.Right);
        }
        else
        {
            _screen.Show("hint");
            _botController.WaitOnSurface(_screen.RobotSpot);
            FlyTo(_placeBesidePlayer);
        }
    }

    private Vector3 PlaceBeside(LandmarkView landmark, float angle)
    {
        return _playerRig.Toward(landmark.Middle, InvitationDistance, MiddleBelowEyes, angle).position;
    }

    /// <summary>The angle to the signpost, or to a landmark that the robot does not ask about when that is closer.</summary>
    private float RoomAround(Vector3 place, LandmarkView invited)
    {
        var direction = _playerRig.FlatDirectionTo(place);
        return _landmarkModel.All
            .Where(landmark => landmark != invited && landmark != _landmarkModel.Current)
            .Select(landmark => landmark.Middle)
            .Append(_signpost.position)
            .Min(middle => Vector3.Angle(direction, _playerRig.FlatDirectionTo(middle)));
    }

    /// <summary>Goes around the player: a straight line to something behind them would go through their head.</summary>
    private void FlyTo(Vector3 place, bool screenToTheLeft = false)
    {
        _isHere = false;
        _isScreenToTheLeft = screenToTheLeft;
        UpdateScreen();

        var eyes = _playerRig.Camera.transform.position;
        var start = transform.position - eyes;
        var end = place - eyes;
        var startAngle = Mathf.Atan2(start.x, start.z) * Mathf.Rad2Deg;
        var turn = Mathf.DeltaAngle(startAngle, Mathf.Atan2(end.x, end.z) * Mathf.Rad2Deg);
        var startDistance = new Vector2(start.x, start.z).magnitude;
        var endDistance = new Vector2(end.x, end.z).magnitude;
        var startSide = _side;

        _flight.Kill();
        _flight = DOVirtual.Float(0, 1, Mathf.Lerp(ShortestFlight, LongestFlight, Mathf.Abs(turn) / 180), time =>
        {
            var distance = Mathf.Lerp(startDistance, endDistance, time) + Detour * Mathf.Sin(time * Mathf.PI);
            var offset = new Vector3(0, Mathf.Lerp(start.y, end.y, time), distance);
            transform.position = eyes + Quaternion.AngleAxis(startAngle + turn * time, Vector3.up) * offset;
            transform.FacePlayerUpright(_playerRig.Camera);
            _side = Mathf.Lerp(startSide, screenToTheLeft ? 1 : 0, time);
            _screen.PlaceRobot(_side);
            if (_isHere || time < RollOutMoment)
                return;

            _isHere = true;
            UpdateScreen();
        }).SetDelay(PackDuration).SetEase(Ease.InOutQuad).SetLink(gameObject);
    }

    /// <summary>The player can read the question now, so they can answer it.</summary>
    private void Ask()
    {
        if (_landmarkModel.Invited == null)
            return;

        ShowKeys();
        SetAsking(true);
    }

    private void ShowKeys()
    {
        _keys.gameObject.SetActive(true);
        _goKey.Prepare(true);
        _stayKey.Prepare(true);
        _goWords.Show();
        _stayWords.Show();
        _keys.DOKill();
        _keys.DOScale(1, KeysDuration).SetEase(Ease.OutCubic).SetLink(gameObject);
        _keys.DOLocalRotate(Vector3.zero, KeysDuration).SetEase(Ease.OutBack).SetLink(gameObject);
    }

    private void HideKeys()
    {
        _keys.DOKill();
        _keys.DOLocalRotate(Vector3.right * FoldedAngle, KeysDuration).SetEase(Ease.InQuad).SetLink(gameObject);
        _keys.DOScale(0, KeysDuration)
            .SetEase(Ease.InQuad)
            .OnComplete(() => _keys.gameObject.SetActive(false))
            .SetLink(gameObject);
    }

    private void SetAsking(bool isAsking)
    {
        _isAsking = isAsking;
        UpdateKeys();
    }

    private void UpdateKeys()
    {
        _goKey.SetEnabled(_isAsking && !_menuModel.IsOpen);
        _stayKey.SetEnabled(_isAsking && !_menuModel.IsOpen);
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        UpdateKeys();
        if (_isHere)
            UpdateScreen();
    }

    /// <summary>The robot rolls up its screen while it is on its way, and while it holds the settings box.</summary>
    private void UpdateScreen()
    {
        if (_isHere && _menuModel.CurrentScreen != MenuScreen.Settings)
        {
            _screen.RollOut(_isScreenToTheLeft);
            return;
        }

        SetAsking(false);
        HideKeys();
        _screen.RollUp();
    }

    private void PutAway(PlayerState state) => PutAway();

    private void PutAway()
    {
        _flight.Kill();
        _hint.Kill();
        _keys.DOKill();
        SetAsking(false);
        _keys.localScale = Vector3.zero;
        _keys.localRotation = Quaternion.Euler(FoldedAngle, 0, 0);
        _keys.gameObject.SetActive(false);
        _isHere = false;
        _screen.PutAway();
    }
}
