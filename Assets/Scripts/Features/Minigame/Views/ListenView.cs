using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The game "Listen", with Sputnik 1. In October 1957 people all over the world heard it beep on their radio, and went
/// outside to see it. The player turns an antenna until the beep is loudest, loses it behind the horizon, and hears it
/// again on the same side: so it flies around the whole Earth. There is no way to lose. When they miss it, it comes back.
/// Then it comes down to them, and takes them along to its launch: see <see cref="SputnikStoryView"/>.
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
    private const string BackLine = "Back";
    private const string OnceLine = "Once";

    /// <summary>Around the Earth once.</summary>
    private const float OrbitMinutes = 96;
    private const float OrbitDuration = 6.5f;
    // Meanwhile the Earth turns to the right under it, so it comes up further to the left. In real life much further
    private const float ShiftPerOrbit = -7;

    // Back to the night of the launch. The clock may whirl, but nobody wants the sky to do that
    private const float BackMinutes = -600;
    private const float BackMinutesOfStars = -110;
    private const float BackDuration = 4.5f;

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
    /// <summary>It hardly moves while the robot explains it, or it would be down before that is over.</summary>
    private const float ExplainedSpeed = .05f;
    /// <summary>When the player finds it. While they still listen it twinkles with every beep, and less when it is hard to hear.</summary>
    private const float FoundTwinkle = 1.6f;
    private const float FaintTwinkle = .35f;

    private const float RocketAngle = 7;
    private const float TimeToTryRocket = 1;

    // The deck has to land first
    private const float PopUpDelay = 2.9f;
    // The robot first says where the player is
    private const float ExplainDelay = 8;
    // Sputnik is shy, and needs some time before it says something
    private const float ShyTime = 3;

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

    [SerializeField]
    private SputnikStoryView _sputnikStory;

    private ExplanationController _explanationController;
    private LandmarkModel _landmarkModel;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PassportController _passportController;
    private TourModel _tourModel;
    private Coroutine _story;
    private float _minutes;
    private Vector3 _place;
    private float _loudestWhirl;
    private int _orbits;
    private int _misses;
    private bool _knowsRocket;
    /// <summary>Sputnik is on its way, or already here to tell its story. For that the player needs no antenna.</summary>
    private bool _isWon;
    private bool _isExplaining;
    private bool _isEndOfJourney;
    /// <summary>The player is at the launch.</summary>
    private bool _isAway;

    private void Awake()
    {
        _explanationController = App.Get<ExplanationController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _botModel = App.Get<BotModel>();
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
        _radio.OnBeep += signal => _sputnik.Twinkle(Mathf.Lerp(FaintTwinkle, 1, signal));
        _place = transform.localPosition;
        _loudestWhirl = _whirl.volume;
        _sputnikStory.OnAskedAgain += LaunchAgain;
        ShowTime(0);
    }

    private void Start()
    {
        // The deck still sails through the clouds, and the player sees its floor
        transform.Hide();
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
        ShowTable();
        _isEndOfJourney = _tourModel.IsGoingHome;
        UpdateButton();
        if (!_isEndOfJourney)
            Tell(Explain());
    }

    private void PutAway(LandmarkView destination)
    {
        _isWon = false;
        if (_isExplaining)
            _sputnik.Remove();
        _isExplaining = false;
        _antenna.PutBack();
        _antenna.SetEnabled(false);
        _sputnikStory.Withdraw();
        StopStory();
        HideTable();
    }

    private void ShowTable()
    {
        transform.DOBring(_place, _botModel).SetDelay(PopUpDelay - BringTweenExtensions.FlightDuration);
    }

    private void HideTable() => transform.DOTakeAway(_botModel);

    private void OnMenuChanged(MenuScreen screen) => UpdateButton();

    private void UpdateButton()
    {
        _antenna.SetEnabled(!_landmarkModel.IsSailing && !_menuModel.IsOpen && !_isEndOfJourney && !_isAway);
    }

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
        yield return _minigameController.WaitForLine(ExplainDelay);
        // Not in the middle of a question
        yield return new WaitWhile(() => _landmarkModel.Invited != null);
        Say(TakeLine);
    }

    private void Begin()
    {
        _minigameController.Begin(_game);
        _minigameController.SetTellingStory(false);
        _radio.SwitchOn();
        _visitor.Leave();
        _sputnikStory.Withdraw();
        _misses = 0;
        _knowsRocket = false;
        _isWon = false;
        _isExplaining = false;
        Tell(Play());
    }

    /// <summary>The player can stop whenever they like, and start again later.</summary>
    private void End()
    {
        _clock.Rattle(0);
        _whirl.Stop();
        _radio.SwitchOff();
        _rocket.Remove();
        // It is what the robot talks about
        if (!_isExplaining)
            _sputnik.Remove();
        if (_isWon)
            return;

        StopStory();
        _minigameController.End();
    }

    private IEnumerator Play()
    {
        Say(FollowLine);
        yield return FindSputnik();
        yield return _minigameController.WaitForLine();
        Say(FoundLine);
        yield return new WaitUntil(() => _sputnik.HasSet);
        yield return _minigameController.WaitForLine();
        Say(GoneLine);
        yield return _minigameController.WaitForLine();
        Say(AroundLine);
        yield return FlyAroundEarth();
        Say(AgainLine);
        yield return FindSputnik();
        yield return _minigameController.WaitForLine();
        Say(WonLine);
        _isWon = true;
        yield return ExplainOrbit();
        yield return _visitor.Arrive(_sputnik.Direction, _sputnik.Remove);
        _passportController.Remember(_guest);
        yield return _minigameController.WaitForLine(ShyTime);
        _antenna.PutBack();
        yield return _sputnikStory.Begin();
        yield return WatchLaunch(false);
    }

    /// <summary>For who is 13 or older: why it doesn't fall down. It stays up there meanwhile, and the hand with the antenna is free.</summary>
    private IEnumerator ExplainOrbit()
    {
        var won = _game.DialogOf(WonLine);
        if (!_explanationController.HasMore(won))
            yield break;

        _sputnik.Speed = ExplainedSpeed;
        yield return _minigameController.WaitForLine();
        _isExplaining = true;
        _antenna.PutBack();
        yield return _explanationController.TellMore(won, null);
        _isExplaining = false;
    }

    /// <param name="isAgain">The player already knows the story around it</param>
    private IEnumerator WatchLaunch(bool isAgain)
    {
        yield return GoToLaunch(isAgain);
        yield return _sputnikStory.End(isAgain);
        _minigameController.End();
        _sputnikStory.Offer();
    }

    /// <summary>The hands of the clock run back, and then the clouds bring the player to that night.</summary>
    private IEnumerator GoToLaunch(bool isAgain)
    {
        var minutes = _minutes;
        _isAway = true;
        UpdateButton();
        Say(isAgain ? OnceLine : BackLine);
        yield return PassTime(BackMinutes, BackMinutesOfStars, BackDuration);
        yield return _minigameController.WaitForLine();
        HideTable();
        yield return _sputnikStory.Watch(() =>
        {
            ShowTime(minutes);
            ShowTable();
        }, isAgain);
        _isAway = false;
        UpdateButton();
    }

    private void LaunchAgain()
    {
        _minigameController.Begin(_game);
        Tell(WatchLaunch(true));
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
                yield return _minigameController.WaitForLine();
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
        _antenna.Buzz(1);
        _sputnik.Twinkle(FoundTwinkle);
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
        _orbits++;
        yield return PassTime(OrbitMinutes, OrbitMinutes, OrbitDuration);
        ShowTime(_minutes + OrbitMinutes);
    }

    /// <param name="minutes">For the clock</param>
    /// <param name="minutesOfStars">When the sky would turn too fast</param>
    private IEnumerator PassTime(float minutes, float minutesOfStars, float duration)
    {
        _whirl.Play();
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / duration);
            _clock.Show(_minutes + minutes * passed);
            _stars.Show(_minutes + minutesOfStars * passed);
            // As fast as the hands go now
            var haste = 4 * time / duration * (1 - time / duration);
            _clock.Rattle(haste);
            _whirl.volume = _loudestWhirl * Mathf.Clamp01(haste * 2.5f);
            yield return null;
        }

        _clock.Rattle(0);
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
