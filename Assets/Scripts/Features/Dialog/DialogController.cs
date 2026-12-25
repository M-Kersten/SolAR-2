using DG.Tweening;
using UnityEngine;

public class DialogController : MonoBehaviour
{
    private const float VisitDelay = .7f;
    private const float MenuDelay = 9;

    private DialogModel _dialogModel;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;
    private Tween _menuHint;
    private bool _knowsMenu;
    private float _silentFrom;
    private float _voiceEndsAt;

    /// <summary>The guide says something, or the player still reads it.</summary>
    public bool IsTalking => Time.time < _silentFrom;

    /// <summary>Somebody's voice can still be heard. Shorter than <see cref="IsTalking"/>, and never for a line without a voice.</summary>
    public bool IsVoiceHeard => Time.time < _voiceEndsAt;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _menuModel.OnScreenChanged += RememberMenu;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= RememberMenu;
    }

    public void Greet() => Talk(_dialogModel.GreetDialog);

    public void ExplainPlacement() => Talk(_dialogModel.ExplainPlacementDialog);

    public void WellDone()
    {
        // In the demo the guide says to which planet they go
        if (!_tourModel.IsDemo)
            Talk(_dialogModel.WellDoneDialog);
        WaitToExplainMenu();
    }

    /// <summary>Somebody else plays from now on, and needs every explanation again.</summary>
    public void MeetNewPlayer()
    {
        _menuHint.Kill();
        _knowsMenu = false;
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
        _silentFrom = Time.time + dialog.Duration;
        _voiceEndsAt = Time.time + dialog.VoiceDuration;
        _dialogModel.StartTalking(dialog, speaker);
    }

    /// <summary>Whoever talks stops in the middle of the line, because the player already goes on.</summary>
    public void FallSilent()
    {
        _silentFrom = _voiceEndsAt = Time.time;
        _dialogModel.FallSilent();
    }
}
