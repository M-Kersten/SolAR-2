using DG.Tweening;
using UnityEngine;

/// <summary>Writes the trips of the player in the passport, and shows it when there is something new in it.</summary>
public class PassportController : MonoBehaviour
{
    /// <summary>Time to see where you are again, after the view has faded in.</summary>
    private const float ShowDelay = .5f;

    private FaderModel _faderModel;
    private MenuController _menuController;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private PlanetInfo _trip;
    private Tween _show;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _menuController = App.Get<MenuController>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += FollowTrip;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= FollowTrip;
    }

    private void FollowTrip(PlayerState state)
    {
        if (_trip != null)
            _passportModel.Add(_trip);

        _trip = state == PlayerState.Surface ? _planetModel.CurrentPlanetInfo : null;
        _show.Kill();
        if (state == PlayerState.Space && _passportModel.Waiting != null)
            _show = DOVirtual.DelayedCall(_faderModel.FadeDuration + ShowDelay, Show, false).SetLink(gameObject);
    }

    /// <summary>A player who already flies to the next planet gets the stamp when they open the passport themselves.</summary>
    private void Show()
    {
        if (_planetModel.Visited == null)
            _menuController.OpenPause();
    }

    /// <summary>The stamp is on the paper.</summary>
    public void FinishStamp() => _passportModel.FinishStamp();
}
