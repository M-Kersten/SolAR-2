using System.Collections.Generic;
using DG.Tweening;
using UnityEngine;

public class DialogController : MonoBehaviour
{
    private const float VisitDelay = .7f;
    private const float MenuDelay = 9;
    /// <summary>The last chord of the music sounds first, when the planets are born.</summary>
    private const float ChordDuration = 1.5f;
    /// <summary>A story can go on in the same moment that a line is over. So the robot waits this long with its answer, in seconds.</summary>
    private const float AnswerDelay = .15f;

    private DialogModel _dialogModel;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;
    /// <summary>What the robot says after this, before anybody else says something.</summary>
    private readonly Queue<DialogItem> _next = new();
    /// <summary>The player changed how old they are, and the robot still has to say what that means.</summary>
    private bool _hasToAnswer;
    private Tween _menuHint;
    private bool _knowsMenu;
    private float _silentFrom;
    private float _voiceEndsAt;

    /// <summary>Somebody says something, or it was only just silent. The next line comes when this is over.</summary>
    public bool IsTalking => Time.time < _silentFrom || _next.Count > 0 || _hasToAnswer;

    /// <summary>Somebody's voice can be heard now. Never for a line without a voice.</summary>
    public bool IsVoiceHeard => Time.time < _voiceEndsAt;

    /// <summary>How long that voice still goes on, in seconds.</summary>
    public float VoiceLeft => Mathf.Max(0, _voiceEndsAt - Time.time);

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _menuModel.OnScreenChanged += RememberMenu;
        _passportModel.OnAudienceChosen += HearAge;
        _playerStateModel.OnStateChanged += ForgetNext;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= RememberMenu;
        _passportModel.OnAudienceChosen -= HearAge;
        _playerStateModel.OnStateChanged -= ForgetNext;
    }

    public void Greet() => Talk(_dialogModel.GreetDialog);

    public void ExplainPlacement() => Talk(_dialogModel.ExplainPlacementDialog);

    /// <summary>The player has put the sun in its place, and the planets are there.</summary>
    /// <param name="first">What the robot says before that. Null when it has nothing to say</param>
    public void WellDone(DialogItem first)
    {
        _next.Clear();
        if (first != null)
        {
            _silentFrom = Time.time + ChordDuration;
            _next.Enqueue(first);
        }

        // In the demo the guide says to which planet they go
        if (!_tourModel.IsDemo)
            _next.Enqueue(_dialogModel.WellDoneDialog);
        WaitToExplainMenu();
    }

    private void Update()
    {
        if (_next.Count > 0 && Time.time >= _silentFrom)
            Say(_next.Dequeue(), null);
        else if (_hasToAnswer && Time.time >= _silentFrom + AnswerDelay)
            AnswerAge();
    }

    /// <summary>Somebody else plays from now on, and needs every explanation again.</summary>
    public void MeetNewPlayer()
    {
        _menuHint.Kill();
        _knowsMenu = false;
    }

    /// <summary>The player already left space, so what the robot still wanted to say there is over.</summary>
    private void ForgetNext(PlayerState state)
    {
        if (state == PlayerState.Space)
            return;

        _next.Clear();
        _hasToAnswer = false;
    }

    private void WaitToExplainMenu()
    {
        _menuHint.Kill();
        _menuHint = DOVirtual.DelayedCall(MenuDelay, ExplainMenu).SetLink(gameObject);
    }

    /// <summary>
    /// Once, when the player floats in space and looks at nothing in particular. In the demo not before the first trip,
    /// because they already have enough to learn, and not any more when they go home.
    /// </summary>
    private void ExplainMenu()
    {
        if (_knowsMenu || _tourModel.IsFinished)
            return;

        if (_playerStateModel.CurrentPlayerState != PlayerState.Space || _planetModel.Visited != null || _menuModel.IsOpen
            || IsTalking || _tourModel.IsAtStart)
        {
            WaitToExplainMenu();
            return;
        }

        _knowsMenu = true;
        Talk(_dialogModel.MenuDialog);
    }

    /// <summary>
    /// A player who opened the pause menu without help needs no explanation. For a new stamp it opens by itself.
    /// </summary>
    private void RememberMenu(MenuScreen screen)
    {
        _knowsMenu |= screen == MenuScreen.Pause && _passportModel.Waiting == null;
    }

    /// <summary>
    /// The player changed it on the settings box, so they hear what that means, as soon as nobody says anything else. At the
    /// kiosk the guide there does this.
    /// </summary>
    private void HearAge() => _hasToAnswer = _playerStateModel.CurrentPlayerState != PlayerState.Intro;

    /// <summary>Who changed their mind while it was waiting, only hears about their last choice.</summary>
    private void AnswerAge()
    {
        _hasToAnswer = false;
        Say(_dialogModel.ReplyTo(_passportModel.Audience), null);
    }

    /// <summary>The guide brings the poster of a planet. When that isn't open yet, he says which one comes first.</summary>
    public void Visit(PlanetInfo planet)
    {
        var isLater = _tourModel.Includes(planet) && !_tourModel.IsOpen(planet);
        var dialog = isLater
            ? _dialogModel.LaterDialog.About(planet.Name, _tourModel.NextStop.Planet.Name)
            : _dialogModel.VisitDialog.About(planet.Name, planet.Name);
        DOVirtual.DelayedCall(VisitDelay, () => Talk(dialog)).SetLink(gameObject);
    }

    /// <param name="speaker">Who says it, when it is not the robot that flies along.</param>
    public void Talk(DialogItem dialog, Mouth speaker = null)
    {
        _next.Clear();
        Say(dialog, speaker);
    }

    /// <summary>The guide tells something longer. The player reads it somewhere else, so there are no words in the view.</summary>
    public void Tell(AudioClip voice)
    {
        var dialog = ScriptableObject.CreateInstance<DialogItem>();
        dialog.Text = "";
        dialog.Sound = voice;
        dialog.Animation = BotAnimation.Do_Talking_Head;
        Talk(dialog);
    }

    private void Say(DialogItem dialog, Mouth speaker)
    {
        _silentFrom = Time.time + dialog.Duration;
        _voiceEndsAt = Time.time + dialog.VoiceDuration;
        _dialogModel.StartTalking(dialog, speaker);
    }

    /// <summary>Whoever talks stops in the middle of the line, because the player already goes on.</summary>
    public void FallSilent()
    {
        _next.Clear();
        _silentFrom = _voiceEndsAt = Time.time;
        _dialogModel.FallSilent();
    }
}
