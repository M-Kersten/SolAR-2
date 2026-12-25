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

    /// <summary>Somebody that the player meets here says something about the game. Gives back how long that takes.</summary>
    public float Say(MinigameInfo game, string line, Mouth speaker)
    {
        var dialog = game.DialogOf(line);
        _dialogController.Talk(dialog, speaker);
        return dialog.Duration;
    }

    /// <summary>Somebody's voice can still be heard, so a new line would cut it off.</summary>
    public bool IsVoiceHeard => _dialogController.IsVoiceHeard;

    /// <summary>Time to read a line, and longer while its voice can still be heard.</summary>
    public WaitUntil WaitForVoice(float readingTime = 0)
    {
        var end = Time.time + readingTime;
        return new WaitUntil(() => Time.time >= end && !IsVoiceHeard);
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
    /// <param name="guest">Who the player meets here, when it says something too</param>
    public IEnumerator TellStory(MinigameInfo game, AudioSource guest = null)
    {
        _landmarkController.Decline();
        _minigameModel.StartStory();
        foreach (var line in game.Story)
        {
            yield return new WaitWhile(() => _menuModel.IsOpen);
            if (line.GuestSays != null)
            {
                guest.PlayOneShot(line.GuestSays);
                yield return new WaitForSeconds(line.GuestSays.length);
            }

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
