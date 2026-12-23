using UnityEngine;

public class PlanetController : MonoBehaviour
{
    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private FaderModel _faderModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
    }

    /// <summary>Sends the robot to a planet. Selecting the planet or the robot after that lands on it.</summary>
    public void Visit(PlanetName planet, Vector3 position)
    {
        _planetModel.UpdatePlanetInfo(planet);
        _dialogController.Visit(planet.ToString());
        _botController.FlyToPlanet(position);
    }

    public void Leave(PlanetName planet)
    {
        if (IsVisiting(planet))
            _botController.BackToPlayer();
    }

    public bool IsVisiting(PlanetName planet)
    {
        return _botModel.CurrentBotState == BotState.Visit && _planetModel.CurrentPlanetInfo.Name == planet;
    }

    public void LandOnPlanet()
    {
        _faderModel.FadeThrough(() =>
        {
            _playerStateModel.UpdateState(PlayerState.Surface);
            RenderSettings.skybox = _planetModel.CurrentPlanetInfo.Skybox;
            RenderSettings.fog = true;
        });
    }

    public void BackToSpace()
    {
        _faderModel.FadeThrough(() =>
        {
            _playerStateModel.UpdateState(PlayerState.Space);
            RenderSettings.skybox = _planetModel.SpaceSkybox;
            RenderSettings.fog = false;
        });
    }
}
