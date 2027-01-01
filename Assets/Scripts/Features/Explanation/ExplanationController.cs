using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// Tells a player of 13 or older more about what they just heard: how it works inside, and how people found that out. For kids
/// nothing happens. It stops as soon as anybody says something else, when the player goes to another place, and when they tap
/// the robot. Who wants to hear it again asks the robot.
/// </summary>
public class ExplanationController : MonoBehaviour
{
    /// <summary>After a player who had heard enough, before somebody says the next line. In seconds.</summary>
    private const float CutOffPause = .5f;

    private BotController _botController;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private ExplanationModel _explanationModel;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlayerStateModel _playerStateModel;

    private readonly List<Told> _told = new();
    private Coroutine _telling;
    /// <summary>The line of this explanation that somebody says now. Any other line means that the player has gone on.</summary>
    private DialogItem _saying;
    private bool _hasHeardEnough;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _explanationModel = App.Get<ExplanationModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += MakeRoom;
        _dialogModel.OnFellSilent += Stop;
        _landmarkModel.OnTravelled += LeavePlace;
        _landmarkModel.OnSetSail += LeavePlace;
        _playerStateModel.OnStateChanged += LeavePlanet;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= MakeRoom;
        _dialogModel.OnFellSilent -= Stop;
        _landmarkModel.OnTravelled -= LeavePlace;
        _landmarkModel.OnSetSail -= LeavePlace;
        _playerStateModel.OnStateChanged -= LeavePlanet;
    }

    /// <summary>
    /// Something follows this line. Never for kids, and not when the player has already heard it on this visit.
    /// </summary>
    public bool HasMore(DialogItem line)
    {
        return line.More != null && _passportModel.Audience == Audience.Teens && _told.All(told => told.Line != line);
    }

    /// <summary>For a story, right after somebody has said a line. When nothing follows that, this is over at once.</summary>
    /// <param name="guest">Who the player is with</param>
    public IEnumerator TellMore(DialogItem line, Mouth guest)
    {
        if (!HasMore(line))
            yield break;

        var told = new Told(line, _dialogModel.Speaker, guest, _landmarkModel.Current);
        _told.Add(told);
        _hasHeardEnough = false;
        Stop();
        // Hand in hand a tap on the robot says nothing, and the player has to be able to stop this
        _botController.LetGoOfHand();
        _telling = StartCoroutine(Tell(told));
        // Somebody else can have cut it off, and a story doesn't talk through them
        yield return new WaitWhile(() => _explanationModel.Current == line.More || _dialogController.IsTalking);
        if (_hasHeardEnough)
            yield return new WaitForSeconds(CutOffPause);
    }

    /// <summary>What the player can hear again here: every line that an explanation followed. The last one comes first.</summary>
    public IEnumerable<DialogItem> ToldHere => _told.Where(IsHere).Select(told => told.Line).Reverse();

    /// <summary>
    /// What the player heard last, for who asks the robot something right after that. Only once, and not when they had heard
    /// enough of it: then they want to know something else.
    /// </summary>
    public bool TryTellLastAgain()
    {
        var last = _told.LastOrDefault(IsHere);
        return last is { ComesFirst: true } && TryTellAgain(last.Line);
    }

    /// <summary>The same line once more, and then everything that belongs to it. False for any other line.</summary>
    public bool TryTellAgain(DialogItem line)
    {
        var told = _told.Where(IsHere).FirstOrDefault(told => told.Line == line);
        if (told == null)
            return false;

        told.ComesFirst = false;
        Stop();
        _telling = StartCoroutine(TellAgain(told));
        return true;
    }

    /// <summary>The player has heard enough. False when nobody explains anything.</summary>
    public bool TryCutOff()
    {
        if (_explanationModel.Current == null)
            return false;

        _hasHeardEnough = true;
        foreach (var told in _told)
            told.ComesFirst = false;
        Stop();
        _dialogController.FallSilent();
        return true;
    }

    private IEnumerator TellAgain(Told told)
    {
        yield return Say(told.Line, told.Speaker);
        yield return Tell(told);
    }

    private IEnumerator Tell(Told told)
    {
        _explanationModel.Begin(told.Line.More, told.Teller, told.Guest);
        foreach (var line in told.Line.More.Lines)
        {
            yield return new WaitWhile(() => _menuModel.IsOpen);
            _explanationModel.GoToNextLine();
            yield return Say(line, told.Teller);
        }

        _telling = null;
        _explanationModel.End();
    }

    private WaitForSeconds Say(DialogItem line, Mouth speaker)
    {
        _saying = line;
        _dialogController.Talk(line, speaker);
        return new WaitForSeconds(line.Duration);
    }

    private void MakeRoom(DialogItem line)
    {
        if (line != _saying)
            Stop();
    }

    private void Stop()
    {
        if (_telling == null)
            return;

        StopCoroutine(_telling);
        _telling = null;
        if (_explanationModel.Current != null)
            _explanationModel.End();
    }

    private void LeavePlace(Vector3 ground) => Stop();

    private void LeavePlace(LandmarkView destination) => Stop();

    /// <summary>The next time that the player lands, everything can be told again.</summary>
    private void LeavePlanet(PlayerState state)
    {
        if (state == PlayerState.Surface)
            return;

        Stop();
        _told.Clear();
    }

    /// <summary>The robot is always there. For somebody else the player has to be at the same place.</summary>
    private bool IsHere(Told told)
    {
        return told.IsFromRobot || told.Place == _landmarkModel.Current && CanTalk(told.Speaker) && CanTalk(told.Teller);
    }

    /// <summary>A place that comes back later is a new copy, and then who told it is gone.</summary>
    private static bool CanTalk(Mouth somebody) => somebody is null || somebody != null && somebody.isActiveAndEnabled;

    private class Told
    {
        public readonly DialogItem Line;
        /// <summary>Who said the line that it began with. Null for the robot.</summary>
        public readonly Mouth Speaker;
        /// <summary>Who told the rest. Null for the robot.</summary>
        public readonly Mouth Teller;
        /// <summary>Who the player was with. Null when nobody else was there.</summary>
        public readonly Mouth Guest;
        public readonly LandmarkView Place;
        public readonly bool IsFromRobot;
        /// <summary>Who asks something hears this first, before they hear where to go.</summary>
        public bool ComesFirst = true;

        public Told(DialogItem line, Mouth speaker, Mouth guest, LandmarkView place)
        {
            Line = line;
            Speaker = speaker;
            Teller = line.More.IsFromRobot ? null : guest;
            Guest = guest;
            Place = place;
            IsFromRobot = Speaker is null && Teller is null;
        }
    }
}
