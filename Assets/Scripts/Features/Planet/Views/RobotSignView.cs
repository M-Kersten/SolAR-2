using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// An enamel sign that the robot holds up on a planet. It says what the robot tells about the place where the player is.
/// When the player points at a landmark, the robot floats that way with the sign, and two keys below it ask for an answer.
/// </summary>
public class RobotSignView : MonoBehaviour
{
    private const float Distance = 1.05f;
    // Further away, so it is clear where the robot wants to go, but close enough to read the sign
    private const float InvitationDistance = 1.6f;
    // The robot is at the left of the player and holds the sign in its right hand, so the sign is further to the left
    private const float Angle = -22;
    private const float GripBelowEyes = .2f;
    // The signpost is at the left of somebody the player meets, so the robot comes to stand at their other side
    private const float AngleBesideNeighbor = 28;
    // Less than this is not worth a flight: the head of the player is never quite still
    private const float SmallestFlight = .3f;

    private const float ShortestFlight = .9f;
    private const float LongestFlight = 1.8f;
    // Around the signpost, which may stand between here and there
    private const float Detour = .35f;
    private const float KeysDuration = .26f;
    // The sign slides up to make room for the keys, or they would hang in front of the robot's face
    private const float RaisedHeight = .115f;
    private const float RaiseDuration = .4f;
    /// <summary>Time to read the welcome first.</summary>
    private const float HintDelay = 7;
    /// <summary>Time to look at a neighbor or at the view, before the robot talks about something else.</summary>
    private const float LongHintDelay = 16;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("Inside the stick. The robot holds it, so it comes out when the sign goes up")]
    private GameObject _rod;

    [SerializeField]
    private PropWords _words;

    [SerializeField, Tooltip("The box with the keys")]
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
        _words.Show(_landmarkModel.IsAtBaseCamp ? _planetModel.CurrentPlanetInfo : _landmarkModel.Current.Info);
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

        _words.Show("invitation", neighbor.Info);
        if (HasTrips)
            WaitForHint(LongHintDelay, ShowFarHint);
    }

    private void ShowFarHint()
    {
        _words.Show("hint");
        // It may still be next to the neighbor, in front of something to travel to
        if (Vector3.Distance(transform.position, _placeBesidePlayer) > SmallestFlight)
            FlyTo(_placeBesidePlayer);
    }

    private bool HasTrips => _landmarkModel.All.Any(landmark => !landmark.IsNearby && landmark != _landmarkModel.Current);

    /// <summary>The player looks at the neighbor, so what the robot tells about it has to be there too.</summary>
    private void WelcomeToNeighbor(LandmarkView landmark)
    {
        _hint.Kill();
        _words.Show(landmark.Info);
        var place = _playerRig.Toward(landmark.Middle, Distance, GripBelowEyes, AngleBesideNeighbor).position;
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
        _words.Show("sail");
        _botController.WaitOnSurface(transform, BotHand.Right);
    }

    private void WelcomeToStop()
    {
        var view = _landmarkModel.Current;
        _placeBesidePlayer = _playerRig.Beside(_playerRig.FlatDirectionTo(view.Middle), Distance, GripBelowEyes, Angle).position;
        _words.Show(view.Info);
        FlyTo(_placeBesidePlayer);
        if (HasTrips)
            WaitForHint(LongHintDelay, ShowHint);
    }

    private void WelcomeToLandmark()
    {
        var landmark = _landmarkModel.Current;
        StandBeside(_playerRig.FlatDirectionTo(landmark.Middle));
        _words.Show(landmark.Info);
    }

    private void StandBeside(Vector3 ahead)
    {
        PutAway();
        _placeBesidePlayer = _playerRig.Beside(ahead, Distance, GripBelowEyes, Angle).position;
        transform.position = _placeBesidePlayer;
        transform.FacePlayerUpright(_playerRig.Camera);
        _visuals.SetActive(true);
        _rod.SetActive(true);
        _botController.WaitOnSurface(transform, BotHand.Right);
    }

    private void UpdateInvitation()
    {
        // When the player leaves the planet, PutAway takes care of the sign
        if (_playerStateModel.CurrentPlayerState != PlayerState.Surface)
            return;

        _hint.Kill();
        SetAsking(false);
        var landmark = _landmarkModel.Invited;
        if (landmark != null)
        {
            _words.Show("invitation", landmark.Info);
            _botController.OfferTrip(transform, BotHand.Right);
            FlyTo(_playerRig.Toward(landmark.Middle, InvitationDistance, GripBelowEyes, Angle).position);
            ShowKeys();
        }
        else
        {
            _words.Show("hint");
            _botController.WaitOnSurface(transform, BotHand.Right);
            FlyTo(_placeBesidePlayer);
            HideKeys();
        }
    }

    /// <summary>Goes around the player: a straight line to something behind them would go through their head.</summary>
    private void FlyTo(Vector3 place)
    {
        var eyes = _playerRig.Camera.transform.position;
        var start = transform.position - eyes;
        var end = place - eyes;
        var startAngle = Mathf.Atan2(start.x, start.z) * Mathf.Rad2Deg;
        var turn = Mathf.DeltaAngle(startAngle, Mathf.Atan2(end.x, end.z) * Mathf.Rad2Deg);
        var startDistance = new Vector2(start.x, start.z).magnitude;
        var endDistance = new Vector2(end.x, end.z).magnitude;

        _flight.Kill();
        _flight = DOVirtual.Float(0, 1, Mathf.Lerp(ShortestFlight, LongestFlight, Mathf.Abs(turn) / 180), time =>
        {
            var distance = Mathf.Lerp(startDistance, endDistance, time) + Detour * Mathf.Sin(time * Mathf.PI);
            var offset = new Vector3(0, Mathf.Lerp(start.y, end.y, time), distance);
            transform.position = eyes + Quaternion.AngleAxis(startAngle + turn * time, Vector3.up) * offset;
            transform.FacePlayerUpright(_playerRig.Camera);
        }).SetEase(Ease.InOutQuad).SetLink(gameObject).OnComplete(() => SetAsking(_landmarkModel.Invited != null));
    }

    private void ShowKeys()
    {
        Raise(RaisedHeight);
        _keys.gameObject.SetActive(true);
        _goKey.Prepare(true);
        _stayKey.Prepare(true);
        _goWords.Show();
        _stayWords.Show();
        _keys.DOKill();
        _keys.DOScale(1, KeysDuration).SetEase(Ease.OutCubic).SetLink(gameObject);
    }

    private void HideKeys()
    {
        Raise(0);
        _keys.DOKill();
        _keys.DOScale(0, KeysDuration)
            .SetEase(Ease.InQuad)
            .OnComplete(() => _keys.gameObject.SetActive(false))
            .SetLink(gameObject);
    }

    private void Raise(float height)
    {
        _visuals.transform.DOKill();
        _visuals.transform.DOLocalMoveY(height, RaiseDuration).SetEase(Ease.InOutQuad).SetLink(gameObject);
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
        // The robot has one hand for this: it puts its sign away while it holds the settings box
        transform.localScale = screen == MenuScreen.Settings ? Vector3.zero : Vector3.one;
    }

    private void PutAway(PlayerState state) => PutAway();

    private void PutAway()
    {
        _flight.Kill();
        _hint.Kill();
        _keys.DOKill();
        SetAsking(false);
        _keys.localScale = Vector3.zero;
        _keys.gameObject.SetActive(false);
        _visuals.transform.DOKill();
        _visuals.transform.localPosition = Vector3.zero;
        _visuals.SetActive(false);
        _rod.SetActive(false);
    }
}
