using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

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
    private SolarPlacementController _placementController;
    private TourModel _tourModel;
    private Tween _departure;
    /// <summary>What it says now is not a question, so a yes doesn't cut it short.</summary>
    private bool _finishesSentence;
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
        _placementController = App.Get<SolarPlacementController>();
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
        var state = _tourModel.IsOpen(_planetModel.CurrentPlanetInfo) ? BotState.Visit : BotState.Idle;
        // It still holds the stamp or the settings box: it takes the poster when it has put that away
        if (HoldsBrought)
        {
            _beforeBringing = (state, handle, hand, null, null);
            return;
        }

        _botModel.UpdateBotState(state);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>Where other views find what the robot carries on its back, and the hand that it holds out.</summary>
    public void ShowBody(Transform backpack, Transform offeredHand)
    {
        _botModel.Backpack = backpack;
        _botModel.OfferedHand = offeredHand;
    }

    /// <summary>Where other views find the top of its head.</summary>
    public void ShowHead(Transform headTop) => _botModel.HeadTop = headTop;

    /// <summary>The robot points at something with one arm, while it says something about that.</summary>
    /// <param name="duration">In seconds</param>
    public void PointAt(Transform target, float duration) => _botModel.PointAt(target, duration);

    /// <summary>The robot looks at something in wonder instead of at the player, until it does something else.</summary>
    public void Marvel(Transform sight)
    {
        if (_botModel.CurrentBotState != BotState.Idle)
            _botModel.UpdateBotState(BotState.Idle);
        _botModel.Marvel(sight);
    }

    /// <summary>
    /// The robot looks at something else than the player, and goes on with what it does. For a photo it looks into the camera.
    /// Null is the player again.
    /// </summary>
    public void LookAt(Transform sight) => _botModel.Marvel(sight);

    /// <summary>For who gets a fright. The one who asks for it decides in every frame how far the robot is from its place.</summary>
    /// <param name="offset">In metres. Zero when it is back</param>
    public void Jump(Vector3 offset) => _botModel.Jump(offset);

    /// <summary>For who hangs in the wind. The one who asks for it decides in every frame how far the robot is turned out of its own way.</summary>
    /// <param name="tilt">In the world. No turn when it is upright again</param>
    public void Lean(Quaternion tilt) => _botModel.Lean(tilt);

    /// <summary>Something falls on its head: it gives way, comes back up and hangs still again within .7 seconds.</summary>
    /// <param name="speed">In metres per second. With 1 it goes 5 centimetres down</param>
    public void Bump(float speed) => _botModel.Bump(speed);

    /// <summary>For who rather doesn't see what comes. When the robot goes to do something else, it opens them by itself.</summary>
    public void CloseEyes(bool areClosed) => _botModel.CloseEyes(areClosed);

    /// <summary>Without its motor there is no flame under it. It needs something else to stay up, like wings.</summary>
    public void SwitchMotor(bool isOn) => _botModel.SwitchMotor(isOn);

    /// <summary>It stays on the robot, whatever that does, until the one who asked for it takes it away.</summary>
    /// <param name="amount">From 0 to 1</param>
    /// <param name="isBlack">Dark dust instead of snow</param>
    public void CoverWithSnow(float amount, bool isBlack = false) => _botModel.CoverWithSnow(amount, isBlack);

    /// <summary>The robot does this once, without words.</summary>
    public void Move(BotAnimation animation) => _botModel.Move(animation);

    /// <summary>The robot goes ahead to a place in the air, and looks where it goes.</summary>
    /// <param name="sight">What is there. When the robot has to look back at the player, call <see cref="LookAt"/></param>
    public void FlyAhead(Transform place, Transform sight)
    {
        // The settings box would stay in the air without a hand. When it is away in time, the robot still comes
        if (HoldsBrought)
        {
            _beforeBringing = (BotState.Idle, null, default, place, null);
            return;
        }

        _botModel.UpdateBotState(BotState.Idle);
        _botModel.Stand(place, null, false);
        _botModel.Marvel(sight);
    }

    /// <summary>The robot waits next to the player.</summary>
    public void WaitOnSurface(Transform place)
    {
        // The player can land again while the robot holds the settings box: it goes there when it has put that away
        if (HoldsBrought)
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
            : _botModel.Thing != null ? BotState.OfferThing
            : BotState.OfferTrip;
        // When its hands are full, it does that as soon as it has put away what it holds
        if (_brought != null)
            _beforeBringing.State = offer;
        else
            _botModel.UpdateBotState(offer);
    }

    /// <summary>The player takes the hand of the robot, or points at the robot and presses.</summary>
    /// <param name="hand">The hand that did that</param>
    /// <param name="playerHand">Where that hand is. Null when they pressed from a distance</param>
    public void SayYes(InteractorHandedness hand, Transform playerHand = null)
    {
        if (!_botModel.IsAsking || _menuModel.IsOpen || _faderModel.IsFading || _departure.IsActive())
            return;

        if (_botModel.CurrentBotState != BotState.OfferHand || !_finishesSentence)
            _dialogController.FallSilent();
        _botModel.HearYes(hand, playerHand);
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
        else if (_botModel.CurrentBotState == BotState.OfferPlace)
            _placementController.Place();
        else if (_botModel.CurrentBotState == BotState.OfferThing)
            WithdrawThing();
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
    /// <param name="finishesSentence">It isn't really a question. Who takes the hand halfway still hears the rest</param>
    public void AskForHand(DialogItem question, bool finishesSentence = false)
    {
        _finishesSentence = finishesSentence;
        _dialogController.Talk(question);
        _botModel.AskForHand(true);
    }

    /// <summary>The robot lets go of the hand of the player, or puts its own hand down when nobody took it.</summary>
    public void LetGoOfHand() => _botModel.AskForHand(false);

    /// <summary>The robot comes closer and holds something out, until the player takes it.</summary>
    /// <param name="thing">It goes to the hand of the robot, and to that of the player, by itself</param>
    public void OfferThing(Transform thing) => _botModel.OfferThing(thing);

    /// <summary>The player has it, or doesn't want it.</summary>
    public void WithdrawThing() => _botModel.OfferThing(null);

    /// <summary>The robot asks if the sun can stay where it is, and comes closer with its hand.</summary>
    /// <param name="question">Null when the player has already heard it</param>
    public void AskAboutPlace(DialogItem question)
    {
        if (question != null)
            _dialogController.Talk(question);
        _botModel.UpdateBotState(BotState.OfferPlace);
    }

    /// <summary>The player moves the sun again, so the robot waits.</summary>
    public void WithdrawPlace()
    {
        if (_botModel.CurrentBotState == BotState.OfferPlace)
            _botModel.UpdateBotState(BotState.Listen);
    }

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
        WithdrawThing();
    }

    // --- Bringing something ---

    private bool HoldsBrought => _brought != null && _botModel.Handle == _brought;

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
            if (state == BotState.OfferPlace)
                _botModel.UpdateBotState(state);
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
