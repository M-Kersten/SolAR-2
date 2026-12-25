using DG.Tweening;
using UnityEngine;

/// <summary>Writes the trips and the story of the player in the passport, and shows it when there is something new in it.</summary>
public class PassportController : MonoBehaviour
{
    /// <summary>Time to see where you are again, after the view has faded in.</summary>
    private const float ShowDelay = .5f;

    private FaderModel _faderModel;
    private LandmarkModel _landmarkModel;
    private MenuController _menuController;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private PlanetInfo _trip;
    private Tween _show;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuController = App.Get<MenuController>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += FollowTrip;
        _planetModel.OnLanded += RememberPlace;
        _landmarkModel.OnArrived += RememberPlace;
        _landmarkModel.OnDocked += RememberPlace;
        _landmarkModel.OnMet += RememberPlace;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= FollowTrip;
        _planetModel.OnLanded -= RememberPlace;
        _landmarkModel.OnArrived -= RememberPlace;
        _landmarkModel.OnDocked -= RememberPlace;
        _landmarkModel.OnMet -= RememberPlace;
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

    /// <summary>For the map. Some planets have no place with a name where the player lands.</summary>
    private void RememberPlace()
    {
        if (_landmarkModel.Current != null)
            RememberPlace(_landmarkModel.Current);
    }

    private void RememberPlace(LandmarkView place) => Remember(place.Info);

    /// <summary>The player met somebody without pointing at them, for example because they came to the player.</summary>
    public void Remember(LandmarkInfo place) => _passportModel.Add(place);

    /// <summary>
    /// Somebody on this planet has answered the question of the story, so that comes in the passport and the player sees it.
    /// Somebody who already did that only says it again.
    /// </summary>
    public void WriteAnswer()
    {
        var planet = _planetModel.CurrentPlanetInfo.Name;
        if (!_passportModel.HasAnswer(planet))
            _passportModel.AddAnswer(planet);
    }

    /// <summary>The one who asked has heard all answers.</summary>
    public void FinishStory() => _passportModel.FinishStory();

    /// <summary>The player has seen the new line.</summary>
    public void FinishWriting() => _passportModel.FinishWriting();

    /// <summary>A player who already flies to the next planet gets the stamp when they open the passport themselves.</summary>
    private void Show()
    {
        if (_planetModel.Visited == null)
            _menuController.OpenPause();
    }

    /// <summary>The stamp is on the paper.</summary>
    public void FinishStamp() => _passportModel.FinishStamp();
}
