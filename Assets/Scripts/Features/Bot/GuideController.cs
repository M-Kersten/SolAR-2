using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The robot as a guide: it knows what comes next. On a planet it leads the player to who lives there, and when they have
/// answered the question of the story it asks to fly on. It does that as soon as it has been quiet for a while, and when
/// nobody answers it puts its hand down and asks again later. Some places do something to the robot itself, and it tells that
/// first. When the player points at it, it tells where they are and what comes next.
/// </summary>
public class GuideController : MonoBehaviour
{
    // All times are in seconds in which nobody says anything
    /// <summary>To look around first.</summary>
    private const float LookTime = 3;
    /// <summary>The same, where there is something to play with.</summary>
    private const float PlayTime = 16;
    /// <summary>Before the robot says what it thinks of a place.</summary>
    private const float RemarkTime = .3f;
    /// <summary>That the robot holds out its hand.</summary>
    private const float AnswerTime = 30;
    /// <summary>The same, when something begins where the player is. Long enough to reach for its hand.</summary>
    private const float ShortAnswerTime = 8;
    /// <summary>The same, when it only wants to look around together. Without the hand of the player it goes on too.</summary>
    private const float TakeHandTime = 14;
    /// <summary>For a player who didn't want to go, or not yet.</summary>
    private const float LeaveAloneTime = 45;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private ExplanationController _explanationController;
    private FaderModel _faderModel;
    private HelpController _helpController;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private MinigameModel _minigameModel;
    private PassportModel _passportModel;
    private PlacementModel _placementModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;
    private MapGuide _map;

    private float _quiet;
    /// <summary>How long it has to be quiet before the robot asks something, or stops asking.</summary>
    private float _patience;
    /// <summary>Where the player was and what came next, when they last asked.</summary>
    private (Object Here, Object Next)? _shownWay;
    /// <summary>The last answer was a chat, so the next one is the way again.</summary>
    private bool _hasChatted;
    /// <summary>What still belongs to the chat that the robot started.</summary>
    private readonly Queue<DialogItem> _restOfChat = new();
    private readonly HashSet<DialogItem> _toldChats = new();
    /// <summary>The planets where the robot told that there is more to see, without being asked.</summary>
    private readonly HashSet<PlanetInfo> _daredOn = new();
    /// <summary>What the robot still wants to say about the place where they are.</summary>
    private readonly Queue<Remark> _remarks = new();
    private float _timeHandInHand;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _explanationController = App.Get<ExplanationController>();
        _faderModel = App.Get<FaderModel>();
        _helpController = App.Get<HelpController>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _minigameModel = App.Get<MinigameModel>();
        _passportModel = App.Get<PassportModel>();
        _placementModel = App.Get<PlacementModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();
        _map = new MapGuide();

        _planetModel.OnLanded += ComeSomewhere;
        _landmarkModel.OnArrived += ComeSomewhere;
        _landmarkModel.OnDocked += ComeSomewhere;
        _minigameModel.OnStarted += _remarks.Clear;
        _minigameModel.OnEnded += LookAround;
        _landmarkModel.OnInvitedChanged += WaitForAnswer;
        _botModel.OnFlightOfferedChanged += WaitForAnswer;
        _botModel.OnHeardYes += HoldHands;
        _passportModel.OnTaken += ForgetChats;
    }

    private void OnDestroy()
    {
        _planetModel.OnLanded -= ComeSomewhere;
        _landmarkModel.OnArrived -= ComeSomewhere;
        _landmarkModel.OnDocked -= ComeSomewhere;
        _minigameModel.OnStarted -= _remarks.Clear;
        _minigameModel.OnEnded -= LookAround;
        _landmarkModel.OnInvitedChanged -= WaitForAnswer;
        _botModel.OnFlightOfferedChanged -= WaitForAnswer;
        _botModel.OnHeardYes -= HoldHands;
        _passportModel.OnTaken -= ForgetChats;
    }

    private bool IsOnPlanet => _playerStateModel.CurrentPlayerState == PlayerState.Surface;
    private bool IsQuestionAsked => _landmarkModel.Invited != null || _botModel.IsFlightOffered;

    // --- Going on by itself ---

    /// <summary>
    /// There is something to try where the player landed, so the robot waits longer before it asks them along.
    /// A question that is still open keeps its own time: where this is called in every frame, it would never end.
    /// </summary>
    public void GiveTime()
    {
        if (!IsQuestionAsked)
            Wait(PlayTime);
    }

    /// <summary>The player does something else first, so the robot puts its hand down and asks again later.</summary>
    public void AskLater()
    {
        _landmarkController.Decline();
        _botController.WithdrawFlight();
        GiveTime();
    }

    /// <summary>
    /// Something begins where the player is, and the robot needs its hands for it. With a question still open, nothing there
    /// would answer the player. Who just asked for a trip still gets a moment to say yes.
    /// </summary>
    /// <returns>False as long as the question is open</returns>
    public bool TryDropQuestion()
    {
        if (IsQuestionAsked && _quiet > ShortAnswerTime)
            AskLater();
        return !IsQuestionAsked;
    }

    private void ComeSomewhere()
    {
        _remarks.Clear();
        if (_landmarkModel.IsFirstVisit)
            foreach (var remark in _landmarkModel.Current.Info.Remarks)
                _remarks.Enqueue(remark);

        LookAround();
    }

    private void LookAround()
    {
        var here = _landmarkModel.Current;
        Wait(_remarks.Count > 0 ? RemarkTime : here != null && here.Info.IsDetour ? PlayTime : LookTime);
    }

    private void WaitForAnswer() => Wait(IsQuestionAsked ? AnswerTime : LeaveAloneTime);

    private void Wait(float patience)
    {
        _quiet = 0;
        _patience = patience;
    }

    private void Update()
    {
        if (!IsOnPlanet || _menuModel.IsOpen || _faderModel.IsFading || _landmarkModel.IsSailing || _dialogController.IsTalking)
        {
            _quiet = 0;
            return;
        }

        _quiet += Time.deltaTime;
        if (_quiet < _patience)
            return;

        if (IsQuestionAsked)
        {
            var staysHere = _botModel.IsFlightOffered;
            _landmarkController.Decline();
            _botController.WithdrawFlight();
            if (staysHere)
                TellThereIsMore();
            return;
        }

        // It lets go when there is nothing left to say, or when nobody took its hand. In a game that is up to the game
        if (_botModel.IsHandAsked && _minigameModel.Current == null && (_remarks.Count == 0 || !_botModel.IsHoldingHands))
        {
            _botController.LetGoOfHand();
            LookAround();
            return;
        }

        if (_remarks.Count > 0)
        {
            Tell(_remarks.Dequeue());
            return;
        }

        Wait(LeaveAloneTime);
        GoOn();
    }

    private void Tell(Remark remark)
    {
        if (remark.AsksForHand)
        {
            _timeHandInHand = remark.QuietAfter;
            _botController.AskForHand(remark.Dialog);
            Wait(TakeHandTime);
            return;
        }

        _dialogController.Talk(remark.Dialog);
        Wait(remark.QuietAfter > 0 ? remark.QuietAfter : _remarks.Count > 0 ? RemarkTime : LookTime);
    }

    /// <summary>For a while nobody says anything: they look.</summary>
    private void HoldHands(Transform playerHand)
    {
        // A yes that comes at the last moment still counts
        _quiet = 0;
        if (_botModel.IsHandAsked)
            Wait(_timeHandInHand);
    }

    /// <summary>Not in the demo, because that has no time for it.</summary>
    private void TellThereIsMore()
    {
        if (!_tourModel.IsDemo && _map.HasMoreInSight)
            _dialogController.Talk(MoreDialogHere);
    }

    private DialogItem MoreDialogHere => _map.Here.MoreDialog != null ? _map.Here.MoreDialog : _botModel.Guide.MoreDialog;

    /// <summary>On some planets the best is on the side. There the robot tells that once, before it asks to fly on.</summary>
    private bool TryDare()
    {
        var here = _map.Here;
        if (here.MoreDialog == null || _tourModel.IsDemo || !_map.HasMoreInSight || !_daredOn.Add(here))
            return false;

        TellThereIsMore();
        GiveTime();
        return true;
    }

    /// <summary>To the next place, or back to space when the story is over here.</summary>
    private void GoOn()
    {
        var place = _map.NextPlace;
        if (IsGameFirst(place))
            return;

        if (place != null)
            _landmarkController.Invite(place);
        else if (_map.IsDone && !TryDare())
            _botController.OfferFlight(_map.HasSeenAll ? _botModel.Guide.LeaveDialog : _botModel.Guide.FlyOnDialog);
    }

    /// <summary>A game goes first, unless it goes on in another place.</summary>
    private bool IsGameFirst(LandmarkView place)
    {
        return _minigameModel.Current != null && (place == null || place.Info.IsDetour || _minigameModel.HidesLandmarks);
    }

    // --- When the player asks ---

    /// <summary>
    /// The player points at the robot to ask something: where are we, and what comes next? When they just heard that, it
    /// tells something else. While somebody explains something, it means that they have heard enough, and right after that
    /// they want to hear it again. False when it can't answer now.
    /// </summary>
    public bool TryAnswer()
    {
        if (!_menuModel.IsOpen && _explanationController.TryCutOff())
            return true;

        var isSomebodyElseTalking = _dialogController.IsTalking && _dialogModel.Speaker != null;
        if (_menuModel.IsOpen || _faderModel.IsFading || isSomebodyElseTalking)
            return false;

        return _playerStateModel.CurrentPlayerState switch
        {
            // While the planets are born there is enough to look at
            PlayerState.Placing => !_placementModel.IsBirth && ExplainPlacing(),
            PlayerState.Space => TryAnswerInSpace(),
            PlayerState.Surface => TryAnswerOnPlanet(),
            _ => false
        };
    }

    private bool ExplainPlacing()
    {
        if (_placementModel.HasBeenGrabbed)
            _dialogController.ExplainPlacement();
        else
            _dialogController.Greet();
        _helpController.ShowNow();
        return true;
    }

    private bool TryAnswerInSpace()
    {
        // At the end of the demo they fly home by themselves
        if (_tourModel.IsFinished)
            return false;

        var next = _tourModel.NextStop;
        var chats = _botModel.Guide.InSpace
            .Where(chat => chat.After == null || _passportModel.HasVisited(chat.After.Name))
            .Select(chat => chat.Dialogs);
        if (TryChat(null, next?.Planet, chats.ToArray()))
            return true;

        if (next == null)
        {
            _dialogController.Talk(_botModel.Guide.AllVisitedDialog);
            return true;
        }

        _dialogController.Talk(next.CallDialog);
        _botModel.PointAt(_planetModel.ViewOf(next.Planet).transform, next.CallDialog.Duration);
        _helpController.ShowNow();
        return true;
    }

    private bool TryAnswerOnPlanet()
    {
        if (_landmarkModel.IsSailing || _minigameModel.IsTellingStory)
            return false;

        // The robot was already going to say something
        if (_remarks.Count > 0 && _minigameModel.Current == null)
        {
            if (!_dialogController.IsTalking)
                Tell(_remarks.Dequeue());
            return true;
        }

        var place = _map.NextPlace;
        if (IsGameFirst(place))
            return TryRepeat(_minigameModel.Current);

        // Most questions are about what they just heard, and where to go is what the robot tells by itself
        if (_explanationController.TryTellLastAgain())
            return true;

        var chats = _explanationController.ToldHere.Concat(_botModel.Guide.ChatsOn(_map.Here)).Select(dialog => new[] { dialog });
        if (TryChat(_landmarkModel.Current, place, chats.ToArray()))
            return true;

        if (place == null && !_map.IsDone)
        {
            _dialogController.Talk(_botModel.Guide.LookAroundDialog);
            return true;
        }

        _dialogController.Talk(_botModel.Guide.WayDialog);
        _botModel.ShowWay(place);
        // The question comes right after that
        Wait(0);
        return true;
    }

    /// <summary>What the player has to do in a game. When the robot is silent, somebody else asked for it.</summary>
    private bool TryRepeat(MinigameInfo game)
    {
        if (_dialogController.IsTalking)
            return false;

        if (_minigameModel.LastLine != null)
            _minigameController.Tell(game, _minigameModel.LastLine);
        else
            _dialogController.Talk(_botModel.Guide.LookAroundDialog);
        return true;
    }

    /// <summary>
    /// Only for a player who just heard where they are and what comes next. When the chat is over, they can hear that again.
    /// </summary>
    private bool TryChat(Object here, Object next, DialogItem[][] chats)
    {
        var isWayKnown = _shownWay == (here, next);
        if (!isWayKnown)
            _restOfChat.Clear();
        _shownWay = (here, next);

        if (_restOfChat.Count == 0)
        {
            _hasChatted = isWayKnown && !_hasChatted && chats.Length > 0;
            if (!_hasChatted)
                return false;

            StartChat(chats);
        }

        var line = _restOfChat.Dequeue();
        if (!_explanationController.TryTellAgain(line))
            _dialogController.Talk(line);
        return true;
    }

    /// <summary>The player took another passport, so maybe it is somebody else.</summary>
    private void ForgetChats()
    {
        _toldChats.Clear();
        _daredOn.Clear();
        _restOfChat.Clear();
        _shownWay = null;
    }

    /// <summary>One that the player has not heard yet. When they have heard them all, it starts again.</summary>
    private void StartChat(DialogItem[][] chats)
    {
        if (chats.All(chat => _toldChats.Contains(chat[0])))
            foreach (var chat in chats)
                _toldChats.Remove(chat[0]);

        var next = chats.First(chat => !_toldChats.Contains(chat[0]));
        _toldChats.Add(next[0]);
        foreach (var dialog in next)
            _restOfChat.Enqueue(dialog);
    }
}
