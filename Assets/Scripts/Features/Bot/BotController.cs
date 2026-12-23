using UnityEngine;

public class BotController : MonoBehaviour
{
    private const float SurfaceDistance = 1;
    private const float SurfaceDrop = .15f;

    private BotModel _botModel;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _playerRig = App.Get<PlayerRig>();
    }

    private void Start()
    {
        _botModel.UpdateBotState(BotState.Idle);
    }

    public void FlyToPlanet(Vector3 location)
    {
        _botModel.GoToPlanet(location);
    }

    /// <summary>Puts the robot in front of the player, just below eye level.</summary>
    public void WaitOnSurface()
    {
        var position = _playerRig.Camera.transform.position
            + _playerRig.FlatForward * SurfaceDistance
            + Vector3.down * SurfaceDrop;

        _botModel.UpdateBotState(BotState.PlanetIdle);
        _botModel.GoToPosition(position, true);
    }

    public void BackToPlayer()
    {
        _botModel.BackToPlayer();
        _botModel.UpdateBotState(BotState.Idle);
    }
}
