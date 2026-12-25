using DG.Tweening;
using UnityEngine;

public class PlanetController : MonoBehaviour
{
    /// <summary>Time for the ticket to come out of the machine before the trip starts.</summary>
    private const float DepartureDelay = .8f;

    private DialogController _dialogController;
    private FaderModel _faderModel;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _playerStateModel.OnStateChanged += ForgetPlanets;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= ForgetPlanets;
    }

    private void ForgetPlanets(PlayerState state)
    {
        _planetModel.PointAt(null);
        _planetModel.Visit(null);
    }

    public void PointAt(PlanetView planet)
    {
        _planetModel.PointAt(planet);
    }

    public void StopPointingAt(PlanetView planet)
    {
        // The other hand may already point at the next planet.
        if (_planetModel.PointedAt == planet)
            _planetModel.PointAt(null);
    }

    /// <summary>The robot shows the poster of a planet. Selecting the same planet again lands on it.</summary>
    public void Select(PlanetView planet)
    {
        if (_planetModel.IsDeparting)
            return;

        if (_planetModel.Visited == planet)
        {
            Land();
            return;
        }

        _planetModel.Visit(planet);
        _dialogController.Visit(_planetModel.CurrentPlanetInfo);
    }

    /// <summary>The robot rolls up its poster and comes back.</summary>
    public void Leave()
    {
        if (_planetModel.IsDeparting)
            return;

        _dialogController.FallSilent();
        _planetModel.Visit(null);
    }

    /// <summary>Buys a ticket to the visited planet and leaves, if the player can go there now.</summary>
    public void Land()
    {
        if (_planetModel.IsDeparting || _planetModel.Visited == null || !_tourModel.IsOpen(_planetModel.CurrentPlanetInfo))
            return;

        _planetModel.Depart();
        DOVirtual.DelayedCall(SayGoodbye(_planetModel.CurrentPlanetInfo.DepartureDialog), TakeOff).SetLink(gameObject);
    }

    /// <summary>Returns the time until the trip starts. The robot may finish its sentence while the view turns black.</summary>
    private float SayGoodbye(DialogItem dialog)
    {
        if (dialog == null)
            return DepartureDelay;

        _dialogController.Talk(dialog);
        return Mathf.Max(DepartureDelay, dialog.Duration - _faderModel.FadeDuration);
    }

    private void TakeOff()
    {
        // The player may have chosen something else in the menu in the meantime
        if (_planetModel.IsDeparting)
            _playerStateController.Land();
    }
}
