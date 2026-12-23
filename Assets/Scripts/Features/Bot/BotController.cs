using UnityEngine;

public class BotController : MonoBehaviour
{
    private BotModel _botModel;
    private PlanetModel _planetModel;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _planetModel = App.Get<PlanetModel>();
    }

    private void Start()
    {
        _botModel.UpdateBotState(BotState.Idle);
    }

    /// <summary>
    /// The robot takes the poster of a planet by its handle and goes wherever the poster goes. A tap on the robot lands on
    /// the planet, so it only shows that when there is something to land on.
    /// </summary>
    public void HoldPoster(Transform handle, BotHand hand)
    {
        _botModel.UpdateBotState(_planetModel.CurrentPlanetInfo.CanLand ? BotState.Visit : BotState.Idle);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>The robot waits next to the player with a sign in its hand.</summary>
    public void WaitOnSurface(Transform handle, BotHand hand)
    {
        _botModel.UpdateBotState(BotState.PlanetIdle);
        _botModel.Hold(handle, hand, true);
    }

    /// <summary>The robot floats with its sign in the direction of a landmark. A tap on the robot is a yes.</summary>
    public void OfferTrip(Transform handle, BotHand hand)
    {
        _botModel.UpdateBotState(BotState.OfferTrip);
        _botModel.Hold(handle, hand, false);
    }

    public void BackToPlayer()
    {
        _botModel.BackToPlayer();
        _botModel.UpdateBotState(BotState.Idle);
    }
}
