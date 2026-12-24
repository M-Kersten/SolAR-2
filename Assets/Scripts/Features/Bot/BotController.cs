using UnityEngine;

public class BotController : MonoBehaviour
{
    private BotModel _botModel;
    private PlanetModel _planetModel;
    private Transform _brought;
    private (BotState State, Transform Handle, BotHand Hand) _beforeBringing;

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
        // The player can land again while the robot holds the settings box: it takes the sign when it has put that away
        if (_brought != null && _botModel.Handle == _brought)
        {
            _beforeBringing = (BotState.PlanetIdle, handle, hand);
            return;
        }

        _botModel.UpdateBotState(BotState.PlanetIdle);
        _botModel.Hold(handle, hand, true);
    }

    /// <summary>The robot floats with its sign in the direction of a landmark. A tap on the robot is a yes.</summary>
    public void OfferTrip(Transform handle, BotHand hand)
    {
        _botModel.UpdateBotState(BotState.OfferTrip);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>The robot lets go of what it has, and brings something for a moment: the settings box or a stamp.</summary>
    public void Bring(Transform handle, BotHand hand)
    {
        // What it already brings is not what it goes back to
        if (_brought == null)
            _beforeBringing = (_botModel.CurrentBotState, _botModel.Handle, _botModel.Hand);

        _brought = handle;
        _botModel.UpdateBotState(BotState.Idle);
        _botModel.Hold(handle, hand, false);
    }

    /// <summary>The robot goes on with what it did before, unless it already does something else.</summary>
    public void PutAway(Transform broughtHandle)
    {
        if (_brought != broughtHandle)
            return;

        _brought = null;
        if (_botModel.Handle != broughtHandle)
            return;

        var (state, handle, hand) = _beforeBringing;
        if (handle == null)
        {
            BackToPlayer();
            return;
        }

        _botModel.UpdateBotState(state);
        _botModel.Hold(handle, hand, false);
    }

    public void BackToPlayer()
    {
        _brought = null;
        _botModel.BackToPlayer();
        _botModel.UpdateBotState(BotState.Idle);
    }
}
