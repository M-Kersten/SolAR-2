using DG.Tweening;
using UnityEngine;

/// <summary>What the robot does: where it is, what it holds, and what it asks. What it tells is up to the GuideController.</summary>
public class BotController : MonoBehaviour
{
    /// <summary>Time to see and to hear that the robot understood, before the trip starts.</summary>
    private const float YesDuration = .55f;

    private BotModel _botModel;
    private DialogController _dialogController;
    private FaderModel _faderModel;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;
    private Tween _departure;
    private Transform _brought;
    private (BotState State, Transform Handle, BotHand Hand, Transform Place, (Transform, BotHand)? Pointing) _beforeBringing;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _landmarkModel.OnInvitedChanged += ChangeQuestion;
        _playerStateModel.OnStateChanged += ForgetQuestion;
    }

    private void Start()
    {
        _botModel.UpdateBotState(BotState.Idle);
    }

    private void OnDestroy()
    {
        _landmarkModel.OnInvitedChanged -= ChangeQuestion;
        _playerStateModel.OnStateChanged -= ForgetQuestion;
    }

    /// <summary>
    /// The robot takes the poster of a planet by its handle and goes wherever the poster goes. A tap on the robot lands on
    /// the planet, so it only shows that when the player can go there.
    /// </summary>
    public void HoldPoster(Transform handle, BotHand hand)
    {
        _botModel.UpdateBotState(_tourModel.IsOpen(_planetModel.CurrentPlanetInfo) ? BotState.Visit : BotState.Idle);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>Where other views find what the robot carries on its back, and the hand that it holds out.</summary>
    public void ShowBody(Transform backpack, Transform offeredHand)
    {
        _botModel.Backpack = backpack;
        _botModel.OfferedHand = offeredHand;
    }

    /// <summary>The robot waits next to the player.</summary>
    public void WaitOnSurface(Transform place)
    {
        // The player can land again while the robot holds the settings box: it goes there when it has put that away
        if (_brought != null && _botModel.Handle == _brought)
        {
            _beforeBringing = (BotState.Listen, null, default, place, null);
            return;
        }

        _botModel.UpdateBotState(BotState.Listen);
        _botModel.Stand(place, null, true);
    }

    // --- Asking something ---

    /// <summary>
    /// The robot floats to where it asks something, and points at what that is about. The player has not heard the question
    /// yet, so nothing is a yes before <see cref="WaitForYes"/>.
    /// </summary>
    public void PointOut(Transform place, Transform target, BotHand hand)
    {
        _botModel.UpdateBotState(BotState.Idle);
        _botModel.Stand(place, (target, hand), false);
    }

    /// <summary>The robot holds out its hand. Taking it is a yes from now on, and so is a tap on the robot.</summary>
    public void WaitForYes()
    {
        var offer = _botModel.IsFlightOffered ? BotState.OfferFlight
            : _botModel.IsHandAsked ? BotState.OfferHand
            : BotState.OfferTrip;
        // When its hands are full, it does that as soon as it has put away what it holds
        if (_brought != null)
            _beforeBringing.State = offer;
        else
            _botModel.UpdateBotState(offer);
    }

    /// <summary>The player takes the hand of the robot, or points at the robot and presses.</summary>
    /// <param name="playerHand">The hand that took it. Null when they pressed from a distance</param>
    public void SayYes(Transform playerHand = null)
    {
        if (!_botModel.IsAsking || _menuModel.IsOpen || _faderModel.IsFading || _departure.IsActive())
            return;

        _dialogController.FallSilent();
        _botModel.HearYes(playerHand);
        _departure = DOVirtual.DelayedCall(YesDuration, Depart).SetLink(gameObject);
    }

    /// <summary>Unless the robot doesn't ask it any more.</summary>
    private void Depart()
    {
        if (_botModel.CurrentBotState == BotState.OfferTrip)
            _landmarkController.Travel();
        else if (_botModel.CurrentBotState == BotState.OfferFlight)
            _playerStateController.BackToSpace();
        else if (_botModel.CurrentBotState == BotState.OfferHand)
            _botModel.UpdateBotState(BotState.HoldHand);
    }

    /// <summary>The robot asks if the player wants to go back to space.</summary>
    public void OfferFlight(DialogItem question)
    {
        _dialogController.Talk(question);
        _botModel.OfferFlight(true);
    }

    /// <summary>The robot doesn't ask to go back to space any more.</summary>
    public void WithdrawFlight() => _botModel.OfferFlight(false);

    /// <summary>The robot asks for the hand of the player, to look around together.</summary>
    public void AskForHand(DialogItem question)
    {
        _dialogController.Talk(question);
        _botModel.AskForHand(true);
    }

    /// <summary>The robot lets go of the hand of the player, or puts its own hand down when nobody took it.</summary>
    public void LetGoOfHand() => _botModel.AskForHand(false);

    /// <summary>The player points at a place, so that is what the robot asks about now.</summary>
    private void ChangeQuestion()
    {
        if (_landmarkModel.Invited != null)
            ForgetQuestion();
    }

    private void ForgetQuestion(PlayerState state) => ForgetQuestion();

    /// <summary>The robot doesn't ask any of these any more, because the player already does something else.</summary>
    public void ForgetQuestion()
    {
        WithdrawFlight();
        LetGoOfHand();
    }

    // --- Bringing something ---

    /// <summary>The robot lets go of what it has, and brings something for a moment: the settings box or a stamp.</summary>
    public void Bring(Transform handle, BotHand hand)
    {
        // What it already brings is not what it goes back to
        if (_brought == null)
        {
            _beforeBringing = (_botModel.CurrentBotState, _botModel.Handle, _botModel.Hand, _botModel.Place,
                _botModel.Pointing);
        }

        _brought = handle;
        _botModel.UpdateBotState(BotState.Idle);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>The robot goes on with what it did before, unless it already does something else.</summary>
    public void PutAway(Transform broughtHandle)
    {
        if (_brought != broughtHandle)
            return;

        _brought = null;
        if (_botModel.Handle != broughtHandle)
            return;

        var (state, handle, hand, place, pointing) = _beforeBringing;
        if (handle == null && place == null)
        {
            BackToPlayer();
            return;
        }

        if (place != null)
            _botModel.Stand(place, pointing, false);
        else
            _botModel.Hold(handle, hand, false);
        _botModel.UpdateBotState(state);
    }

    public void BackToPlayer()
    {
        _brought = null;
        _botModel.BackToPlayer();
        _botModel.UpdateBotState(BotState.Listen);
    }
}
