using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The game "Listen", with Sputnik 1. In October 1957 people all over the world heard it beep on their radio, and went
/// outside to see it. The player turns an antenna until the beep is loudest, loses it behind the horizon, and hears it
/// again on the same side: so it flies around the whole Earth. There is no way to lose. When they miss it, it comes back.
/// At the end of the journey the radio is for the answers, and then there is no game: see <see cref="HomecomingView"/>.
/// </summary>
public class ListenView : MonoBehaviour
{
    // Names of the lines in the settings of the game
    private const string TakeLine = "Take";
    private const string FollowLine = "Follow";
    private const string RocketLine = "Rocket";
    private const string FoundLine = "Found";
    private const string GoneLine = "Gone";
    private const string AroundLine = "Around";
    private const string AgainLine = "Again";
    private const string LateLine = "Late";
    private const string WonLine = "Won";

    /// <summary>Around the Earth once.</summary>
    private const float OrbitMinutes = 96;
    private const float OrbitDuration = 6.5f;
    // Meanwhile the Earth turns to the right under it, so it comes up further to the left. In real life much further
    private const float ShiftPerOrbit = -7;

    // To the left and right of the satellite, in degrees. It gets easier every time that the player misses it
    private const float Tolerance = 9;
    private const float ExtraTolerance = 3;
    private const float LargestTolerance = 18;
    // It adds up, so a hand that shakes gets there too
    private const float TimeToFind = 1.3f;
    private const float HearingAngle = 24;
    // From everywhere, so there is always something to follow
    private const float HearingFromAfar = .16f;
    private const float FoundBrightness = 2.6f;
    // The player has seen it, so it may hurry
    private const float FoundSpeed = 2.4f;

    private const float RocketAngle = 7;
    private const float TimeToTryRocket = 1;

    // The deck has to land first
    private const float PopUpDelay = 2.9f;
    private const float PopUpDuration = .55f;
    private const float PutAwayDuration = .3f;
    // The robot first says where the player is
    private const float ExplainDelay = 8;
    private const float ReadingTime = 3.6f;
    // Sputnik is shy, and needs some time before it says something
    private const float LastReadingTime = 5;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField]
    private HandAntennaView _antenna;

    [SerializeField]
    private RadioView _radio;

    [SerializeField]
    private AlarmClockView _clock;

    [SerializeField, Tooltip("A loop, for when the time flies")]
    private AudioSource _whirl;

    [SerializeField]
    private AudioSource _foundSound;

    [SerializeField]
    private TurningStarsView _stars;

    [SerializeField]
    private SatelliteView _sputnik;

    [SerializeField, Tooltip("The rocket that brought Sputnik up. It flies in front of it, and is much easier to see")]
    private SatelliteView _rocket;

    [SerializeField]
    private SkyVisitorView _visitor;

    [SerializeField, Tooltip("Who the visitor is, for the passport and the map")]
    private LandmarkInfo _guest;

    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PassportController _passportController;
    private TourModel _tourModel;
    private Coroutine _story;
    private float _minutes;
    private int _orbits;
    private int _misses;
    private bool _knowsRocket;
    /// <summary>Sputnik is on its way, or already here to tell its story. For that the player needs no antenna.</summary>
    private bool _isWon;
    private bool _isEndOfJourney;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _passportController = App.Get<PassportController>();
        _tourModel = App.Get<TourModel>();

        _landmarkModel.OnDocked += PopUp;
        _landmarkModel.OnSetSail += PutAway;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _antenna.OnTaken += Begin;
        _antenna.OnPutBack += End;
        _radio.OnBeep += _antenna.Buzz;
        ShowTime(0);
    }

    private void Start()
    {
        // The deck still sails through the clouds, and the player sees its floor
        transform.localScale = Vector3.zero;
        _antenna.SetEnabled(false);
    }

    private void OnDestroy()
    {
        _landmarkModel.OnDocked -= PopUp;
        _landmarkModel.OnSetSail -= PutAway;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void PopUp()
    {
        transform.DOScale(1, PopUpDuration).SetDelay(PopUpDelay).SetEase(Ease.OutBack).SetLink(gameObject);
        _isEndOfJourney = _tourModel.IsGoingHome;
        UpdateButton();
        if (!_isEndOfJourney)
            Tell(Explain());
    }

    private void PutAway(LandmarkView destination)
    {
        _isWon = false;
        _antenna.PutBack();
        _antenna.SetEnabled(false);
        StopStory();
        transform.DOKill();
        transform.DOScale(0, PutAwayDuration).SetEase(Ease.InQuad).SetLink(gameObject);
    }

    private void OnMenuChanged(MenuScreen screen) => UpdateButton();

    private void UpdateButton() => _antenna.SetEnabled(!_landmarkModel.IsSailing && !_menuModel.IsOpen && !_isEndOfJourney);

    private void Update()
    {
        if (_antenna.IsTaken)
            _radio.Tune(_sputnik.IsUp ? Hearing() : 0, _sputnik.IsUp);
    }

    private float Hearing()
    {
        var angle = Vector3.Angle(_antenna.Direction, _sputnik.Direction);
        var near = Mathf.Exp(-(angle * angle) / (HearingAngle * HearingAngle));
        var far = HearingFromAfar * (1 + Mathf.Cos(angle * Mathf.Deg2Rad)) / 2;
        return Mathf.Lerp(far, 1, near);
    }

    private void Tell(IEnumerator story)
    {
        StopStory();
        _story = StartCoroutine(story);
    }

    private void StopStory()
    {
        if (_story != null)
            StopCoroutine(_story);
    }

    private IEnumerator Explain()
    {
        yield return _minigameController.WaitForVoice(ExplainDelay);
        // Not in the middle of a question
        yield return new WaitWhile(() => _landmarkModel.Invited != null);
        Say(TakeLine);
    }

    private void Begin()
    {
        _minigameController.Begin(_game);
        _radio.SwitchOn();
        _visitor.Leave();
        _misses = 0;
        _knowsRocket = false;
        _isWon = false;
        Tell(Play());
    }

    /// <summary>The player can stop whenever they like, and start again later.</summary>
    private void End()
    {
        _whirl.Stop();
        _radio.SwitchOff();
        _sputnik.Remove();
        _rocket.Remove();
        if (_isWon)
            return;

        StopStory();
        _minigameController.End();
    }

    private IEnumerator Play()
    {
        Say(FollowLine);
        yield return FindSputnik();
        yield return _minigameController.WaitForVoice();
        Say(FoundLine);
        yield return new WaitUntil(() => _sputnik.HasSet);
        yield return _minigameController.WaitForVoice();
        Say(GoneLine);
        yield return _minigameController.WaitForVoice(ReadingTime);
        Say(AroundLine);
        yield return FlyAroundEarth();
        Say(AgainLine);
        yield return FindSputnik();
        yield return _minigameController.WaitForVoice();
        Say(WonLine);
        _isWon = true;
        yield return _visitor.Arrive(_sputnik.Direction, _sputnik.Remove);
        _passportController.Remember(_guest);
        yield return _minigameController.WaitForVoice(LastReadingTime);
        _antenna.PutBack();
        yield return _minigameController.TellStory(_game, _visitor.Voice);
        _minigameController.End();
    }

    private IEnumerator FindSputnik()
    {
        Rise();
        var found = 0f;
        var tried = 0f;
        while (found < TimeToFind)
        {
            yield return null;
            if (_sputnik.HasSet)
            {
                _misses++;
                Say(LateLine);
                yield return _minigameController.WaitForVoice(ReadingTime);
                yield return FlyAroundEarth();
                Rise();
                found = 0;
                continue;
            }

            if (_sputnik.IsUp && IsAimedAt(_sputnik, Mathf.Min(Tolerance + ExtraTolerance * _misses, LargestTolerance)))
                found += Time.deltaTime;

            if (_knowsRocket || !_rocket.IsUp || !IsAimedAt(_rocket, RocketAngle))
                continue;

            tried += Time.deltaTime;
            if (tried < TimeToTryRocket)
                continue;

            _knowsRocket = true;
            Say(RocketLine);
        }

        _foundSound.Play();
        _sputnik.Brightness = FoundBrightness;
        _sputnik.Speed = FoundSpeed;
    }

    private bool IsAimedAt(SatelliteView satellite, float tolerance)
    {
        return Vector3.Angle(_antenna.Direction, satellite.Direction) < tolerance;
    }

    private void Rise()
    {
        var shift = ShiftPerOrbit * (_orbits % 3);
        _sputnik.Rise(shift);
        _rocket.Rise(shift);
    }

    /// <summary>Behind the horizon there is nothing to see. The clock and the stars show how long it takes.</summary>
    private IEnumerator FlyAroundEarth()
    {
        var start = _minutes;
        _orbits++;
        _whirl.Play();
        for (var time = 0f; time < OrbitDuration; time += Time.deltaTime)
        {
            ShowTime(start + OrbitMinutes * Mathf.SmoothStep(0, 1, time / OrbitDuration));
            yield return null;
        }

        ShowTime(start + OrbitMinutes);
        _whirl.Stop();
    }

    private void ShowTime(float minutes)
    {
        _minutes = minutes;
        _clock.Show(minutes);
        _stars.Show(minutes);
    }

    private void Say(string line) => _minigameController.Tell(_game, line);
}
