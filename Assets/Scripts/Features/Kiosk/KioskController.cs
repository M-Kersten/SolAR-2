using DG.Tweening;
using UnityEngine;

/// <summary>What the player does at the travel kiosk, where every session starts.</summary>
public class KioskController : MonoBehaviour
{
    private const string VisitedKey = "KioskVisited";
    /// <summary>Time for the settings box to swing up, so that it doesn't hang in front of the guide.</summary>
    private const float PutAwayDuration = .43f;
    /// <summary>Time for the ticket to come out of the slot, and for the player to read it.</summary>
    private const float TicketDuration = 1.1f;

    private FaderModel _faderModel;
    private KioskModel _kioskModel;
    private MenuController _menuController;
    private MenuModel _menuModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _kioskModel = App.Get<KioskModel>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _kioskModel.Prepare(PlayerPrefs.GetInt(VisitedKey) == 1);
        _playerStateModel.OnStateChanged += PrepareForReturn;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= PrepareForReturn;
    }

    /// <summary>When the player leaves, because then no view looks at the model.</summary>
    private void PrepareForReturn(PlayerState state)
    {
        if (state != PlayerState.Intro)
            _kioskModel.Prepare(_kioskModel.IsGuideThere);
    }

    public void RingBell()
    {
        if (_kioskModel.IsGuideThere)
            return;

        PlayerPrefs.SetInt(VisitedKey, 1);
        PlayerPrefs.Save();
        _kioskModel.CallGuide();
    }

    /// <summary>Prints a ticket to space and goes there. The settings box goes up first when it is in the way.</summary>
    public void Explore()
    {
        if (_kioskModel.IsDeparting)
            return;

        var wait = _menuModel.CurrentScreen == MenuScreen.Settings ? PutAwayDuration : 0;
        _kioskModel.Depart();
        _menuController.Close();
        DOTween.Sequence()
            .AppendInterval(wait)
            .AppendCallback(_kioskModel.PrintTicket)
            .AppendInterval(TicketDuration)
            .AppendCallback(_playerStateController.MoveSolarSystem)
            .SetLink(gameObject);
    }

    /// <summary>Plays the first visit again, with the card and the bell.</summary>
    public void StartOver()
    {
        if (_faderModel.IsFading)
            return;

        _menuController.Close();
        _kioskModel.Prepare(false);
        _playerStateController.BackToMainMenu();
    }
}
