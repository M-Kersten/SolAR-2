using DG.Tweening;
using UnityEngine;

public class PlanetController : MonoBehaviour
{
    /// <summary>Time for the ticket to come out of the machine before the trip starts.</summary>
    private const float DepartureDelay = .8f;

    private DialogController _dialogController;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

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
        _dialogController.Visit(planet.PlanetName.ToString());
    }

    /// <summary>The robot rolls up its poster and comes back.</summary>
    public void Leave()
    {
        if (!_planetModel.IsDeparting)
            _planetModel.Visit(null);
    }

    /// <summary>Buys a ticket to the visited planet and leaves, if there is a landscape to land on.</summary>
    public void Land()
    {
        if (_planetModel.IsDeparting || _planetModel.Visited == null || !_planetModel.CurrentPlanetInfo.CanLand)
            return;

        _planetModel.Depart();
        DOVirtual.DelayedCall(DepartureDelay, TakeOff).SetLink(gameObject);
    }

    private void TakeOff()
    {
        // The player may have chosen something else in the menu in the meantime
        if (_planetModel.IsDeparting)
            _playerStateController.Land();
    }
}
