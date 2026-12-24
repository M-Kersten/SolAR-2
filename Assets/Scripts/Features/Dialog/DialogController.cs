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
    private Tween _menuHint;
    private bool _knowsMenu;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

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
        Talk(_dialogModel.WellDoneDialog);
        WaitToExplainMenu();
    }

    private void WaitToExplainMenu()
    {
        _menuHint.Kill();
        _menuHint = DOVirtual.DelayedCall(MenuDelay, ExplainMenu).SetLink(gameObject);
    }

    /// <summary>Once, when the player floats in space and looks at nothing in particular.</summary>
    private void ExplainMenu()
    {
        if (_knowsMenu)
            return;

        if (_playerStateModel.CurrentPlayerState != PlayerState.Space || _planetModel.Visited != null || _menuModel.IsOpen)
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

    public void Visit(string planetName)
    {
        var dialog = Instantiate(_dialogModel.VisitDialog);
        dialog.Text = dialog.Text.Replace("[Planet]", planetName);
        DOVirtual.DelayedCall(VisitDelay, () => Talk(dialog)).SetLink(gameObject);
    }

    /// <param name="speaker">The middle of who says it, when it is not the robot that flies along.</param>
    public void Talk(DialogItem dialog, Transform speaker = null)
    {
        _dialogModel.StartTalking(dialog, speaker);
    }
}
