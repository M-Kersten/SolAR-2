using DG.Tweening;
using UnityEngine;

/// <summary>Writes the trips and the story of the player in the passport, and shows it when there is something new in it.</summary>
public class PassportController : MonoBehaviour
{
    /// <summary>Time to see where you are again, after the view has faded in.</summary>
    private const float ShowDelay = .5f;
    /// <summary>In slow frames it takes longer until the view is there. After this it looks again. In seconds</summary>
    private const float LookAgain = .1f;

    private FaderModel _faderModel;
    private KioskController _kioskController;
    private LandmarkModel _landmarkModel;
    private MenuController _menuController;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private PlanetInfo _trip;
    private Tween _show;
    /// <summary>The player comes back in space, and it is still black.</summary>
    private bool _isBack;
    /// <summary>The player is on the way to the kiosk, and there the passport will be empty.</summary>
    private bool _isStartingOver;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _kioskController = App.Get<KioskController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuController = App.Get<MenuController>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += FollowTrip;
        _faderModel.OnReveal += ShowSoon;
        _planetModel.OnLanded += RememberPlace;
        _landmarkModel.OnArrived += RememberPlace;
        _landmarkModel.OnDocked += RememberPlace;
        _landmarkModel.OnMet += RememberPlace;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= FollowTrip;
        _faderModel.OnReveal -= ShowSoon;
        _planetModel.OnLanded -= RememberPlace;
        _landmarkModel.OnArrived -= RememberPlace;
        _landmarkModel.OnDocked -= RememberPlace;
        _landmarkModel.OnMet -= RememberPlace;
    }

    private void FollowTrip(PlayerState state)
    {
        if (_trip != null)
            _passportModel.Add(_trip);
        // After the last trip, or that would be the first one in the new passport
        if (_isStartingOver && state == PlayerState.Intro)
            _passportModel.Clear();
        _isStartingOver = false;

        _trip = state == PlayerState.Surface ? _planetModel.CurrentPlanetInfo : null;
        _show.Kill();
        _isBack = state == PlayerState.Space;
    }

    /// <summary>From here on and not earlier, because it can take long until the place is ready.</summary>
    private void ShowSoon()
    {
        if (_isBack && _passportModel.Waiting != null)
            ShowAfter(_faderModel.FromBlack + ShowDelay);

        _isBack = false;
    }

    private void ShowAfter(float delay) => _show = DOVirtual.DelayedCall(delay, Show, false).SetLink(gameObject);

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

    /// <summary>Another passport from the counter of the kiosk, to go on with that journey or to start a new one.</summary>
    public void Take(int number) => _passportModel.Take(number);

    /// <summary>
    /// The whole game from the beginning, in the same passport: everything in it is gone, and nobody is at the kiosk until the
    /// player rings the bell. The other passports stay as they are.
    /// </summary>
    public void StartOver()
    {
        if (_faderModel.IsFading)
            return;

        _isStartingOver = true;
        _kioskController.StartOver();
    }

    /// <summary>The one who asked has heard all answers.</summary>
    public void FinishStory() => _passportModel.FinishStory();

    /// <summary>The player said how old they are, so the guide knows how much to explain.</summary>
    public void ChooseAudience(Audience audience) => _passportModel.ChooseAudience(audience);

    /// <summary>The player drew something on the stone on Mercury, or wiped it out.</summary>
    public void KeepDrawing(string drawing) => _passportModel.KeepDrawing(drawing);

    /// <summary>The player has seen the new line.</summary>
    public void FinishWriting() => _passportModel.FinishWriting();

    /// <summary>A player who already flies to the next planet gets the stamp when they open the passport themselves.</summary>
    private void Show()
    {
        if (_faderModel.IsFading)
            ShowAfter(LookAgain);
        else if (_planetModel.Visited == null)
            _menuController.OpenPause();
    }

    /// <summary>The passport opens for a new stamp. When it is about a trip with a lesson, and the first one, the guide shows that too.</summary>
    public void StartFirstLesson() => _passportModel.StartFirstLesson();

    /// <summary>The player knows where the lessons are, or doesn't want to see one now. Then he shows it after a later trip.</summary>
    public void FinishFirstLesson() => _passportModel.FinishFirstLesson();

    /// <summary>The stamp is on the paper.</summary>
    public void FinishStamp() => _passportModel.FinishStamp();
}
