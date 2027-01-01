using System.Collections;
using UnityEngine;

/// <summary>Starts and ends the games on the planets. The game itself decides when, and what the robot says.</summary>
public class MinigameController : MonoBehaviour
{
    private BotController _botController;
    private DialogController _dialogController;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameModel _minigameModel;
    private PassportController _passportController;
    private PassportModel _passportModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _dialogController = App.Get<DialogController>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameModel = App.Get<MinigameModel>();
        _passportController = App.Get<PassportController>();
        _passportModel = App.Get<PassportModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += LeavePlanet;
        _landmarkModel.OnTravelled += LeaveStory;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= LeavePlanet;
        _landmarkModel.OnTravelled -= LeaveStory;
    }

    public void Begin(MinigameInfo game)
    {
        // The robot can't ask to travel and explain a game at the same time
        _landmarkController.Decline();
        _botController.ForgetQuestion();
        _minigameModel.Begin(game);
    }

    public void Tell(MinigameInfo game, string line)
    {
        _minigameModel.Tell(game, line);
        _dialogController.Talk(game.DialogOf(line));
    }

    /// <summary>For a part of the game in which the robot has to be somewhere else. It flies there when it says something.</summary>
    /// <param name="angle">In degrees to the right of the place itself. 0 when it can stay where it is</param>
    public void PlaceRobot(float angle) => _minigameModel.PlaceRobot(angle);

    /// <summary>The same, but it flies there now. For example while there is nothing to see but clouds.</summary>
    public void MoveRobot(float angle) => _minigameModel.MoveRobot(angle);

    /// <summary>For a special moment: this instead of the music of the planet, until the player leaves the planet.</summary>
    /// <param name="volume">From 0 to 1, during the game. After that it is as loud as always</param>
    public void PlayMusic(AudioClip music, float volume) => _minigameModel.PlayMusic(music, volume);

    /// <summary>The music holds its breath when it gets scary, until everything turns out well.</summary>
    /// <param name="by">Who asks for it. They also have to bring the music back, but leaving the planet does that too</param>
    public void HushMusic(object by, bool isHushed) => _minigameModel.HushMusic(by, isHushed);

    /// <summary>The robot only says this when the player asks what to do.</summary>
    public void Remember(string line) => _minigameModel.RememberLine(line);

    /// <summary>Somebody that the player meets here says something about the game. Gives back how long that takes.</summary>
    public float Say(MinigameInfo game, string line, Mouth speaker)
    {
        var dialog = game.DialogOf(line);
        _dialogController.Talk(dialog, speaker);
        return dialog.Duration;
    }

    /// <summary>Somebody says something, or it was only just silent. A new line would come too early.</summary>
    public bool IsTalking => _dialogController.IsTalking;

    /// <summary>Somebody's voice can be heard now.</summary>
    public bool IsVoiceHeard => _dialogController.IsVoiceHeard;

    /// <summary>Until somebody can say the next line.</summary>
    /// <param name="atLeast">In seconds, when the player has something to see first</param>
    public WaitUntil WaitForLine(float atLeast = 0)
    {
        var end = Time.time + atLeast;
        return new WaitUntil(() => Time.time >= end && !IsTalking);
    }

    /// <summary>The robot says nothing until it has a new line.</summary>
    public void FallSilent()
    {
        _minigameModel.ForgetLine();
        _dialogController.FallSilent();
    }

    /// <summary>
    /// The robot tells the story that belongs to a game, line by line. For the end of a game, before <see cref="End"/>, so
    /// that nothing else asks for attention. It waits while the player has the menu open, and until it is over the player
    /// can't choose another place to go to.
    /// </summary>
    public IEnumerator TellStory(MinigameInfo game)
    {
        _landmarkController.Decline();
        _minigameModel.StartStory();
        foreach (var line in game.Story)
        {
            yield return new WaitWhile(() => _menuModel.IsOpen);
            Tell(game, line.Name);
            if (line.AsksForStamp)
                _minigameModel.AskForStamp();
            yield return new WaitForSeconds(line.Dialog.Duration);
            yield return new WaitWhile(() => _minigameModel.IsStampAsked);
            if (line.IsAnswer)
                yield return WriteAnswer();
        }

        _minigameModel.LeaveStory();
    }

    /// <summary>
    /// For a game that tells its story in its own way. As long as it does that, the robot answers no questions, and nobody helps
    /// the player to find the next place.
    /// </summary>
    public void SetTellingStory(bool isTelling)
    {
        if (isTelling)
            _minigameModel.StartStory();
        else
            _minigameModel.LeaveStory();
    }

    /// <summary>
    /// Who the player meets here has just answered the question of the story. It goes on when the player has seen how that
    /// comes in their passport.
    /// </summary>
    public IEnumerator WriteAnswer()
    {
        _minigameModel.Complete();
        _passportController.WriteAnswer();
        yield return new WaitWhile(() => _passportModel.IsWriting);
    }

    /// <summary>
    /// The one who asked that question has heard all answers. It goes on when the player has seen that in their passport too.
    /// </summary>
    public IEnumerator FinishStory()
    {
        _minigameModel.Complete();
        _passportController.FinishStory();
        yield return new WaitWhile(() => _passportModel.IsWriting);
    }

    /// <summary>The player put a stamp in the passport of the robot.</summary>
    public void StampGuidePassport() => _minigameModel.ReceiveStamp();

    public void End() => _minigameModel.End();

    /// <summary>The player had already said yes to another place when the story began.</summary>
    private void LeaveStory(Vector3 ground) => _minigameModel.LeaveStory();

    private void LeavePlanet(PlayerState state)
    {
        if (state != PlayerState.Surface)
            _minigameModel.LeavePlanet();
    }
}
