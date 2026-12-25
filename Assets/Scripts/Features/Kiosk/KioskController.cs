using DG.Tweening;
using UnityEngine;

/// <summary>What the player does at the travel kiosk, where every session starts.</summary>
public class KioskController : MonoBehaviour
{
    private const string VisitedKey = "KioskVisited";
    /// <summary>Time for the settings box to swing up, so that it doesn't hang in front of the guide.</summary>
    private const float PutAwayDuration = .43f;
    /// <summary>Time for the ticket to come out of the slot, and for the player to read it.</summary>
    private const float TicketDuration = .6f;
    private const float ReadDuration = .5f;

    private FaderModel _faderModel;
    private KioskModel _kioskModel;
    private MenuController _menuController;
    private MenuModel _menuModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private SolarPlacementController _solarPlacementController;
    private Sequence _departure;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _kioskModel = App.Get<KioskModel>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _solarPlacementController = App.Get<SolarPlacementController>();

        _kioskModel.Prepare(!Edition.IsDemo && PlayerPrefs.GetInt(VisitedKey) == 1);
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

        if (!Edition.IsDemo)
        {
            PlayerPrefs.SetInt(VisitedKey, 1);
            PlayerPrefs.Save();
        }

        _kioskModel.CallGuide();
    }

    /// <summary>The end of the demo.</summary>
    public void SayFarewell() => _kioskModel.SayFarewell();

    /// <summary>The guide is gone, and the card asks to ring the bell again.</summary>
    public void WaitForNextPlayer() => _kioskModel.Prepare(false);

    /// <summary>
    /// Prints a ticket to space, and then space comes to the player: the kiosk leaves the room and its lamp becomes the sun.
    /// The settings box goes up first when it is in the way.
    /// </summary>
    public void Explore()
    {
        if (_kioskModel.IsDeparting)
            return;

        var wait = _menuModel.CurrentScreen == MenuScreen.Settings ? PutAwayDuration : 0;
        _kioskModel.Depart();
        _menuController.Close();
        _departure = DOTween.Sequence()
            .AppendInterval(wait)
            .AppendCallback(_kioskModel.PrintTicket)
            .AppendInterval(TicketDuration)
            // The picture halts for a moment. Now nothing moves, so nobody sees it
            .AppendCallback(_solarPlacementController.Prepare)
            .AppendInterval(ReadDuration)
            .AppendCallback(_kioskModel.StartSunrise)
            .SetLink(gameObject);
    }

    /// <summary>The light of the lamp is where the sun has to be. Unless the player has already gone back to the start.</summary>
    public void RiseSun()
    {
        if (_kioskModel.IsDeparting && !_faderModel.IsFading)
            _playerStateController.RiseSun();
    }

    /// <summary>Plays the first visit again, with the card and the bell.</summary>
    public void StartOver()
    {
        if (_faderModel.IsFading)
            return;

        _departure.Kill();
        _menuController.Close();
        _kioskModel.Prepare(false);
        _playerStateController.BackToMainMenu();
    }
}
