using UnityEngine;

public class PlanetController : MonoBehaviour
{
    private BotController _botController;
    private DialogController _dialogController;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _botController = App.Get<BotController>();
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

    /// <summary>Sends the robot to a planet. Selecting the same planet again lands on it.</summary>
    public void Select(PlanetView planet)
    {
        if (_planetModel.Visited == planet)
        {
            Land();
            return;
        }

        _planetModel.Visit(planet);
        _dialogController.Visit(planet.PlanetName.ToString());
        _botController.FlyToPlanet(planet.transform.position);
    }

    public void Leave()
    {
        _planetModel.Visit(null);
        _botController.BackToPlayer();
    }

    public void Land()
    {
        _playerStateController.Land();
    }
}
