using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// The launch of Sputnik 1, in the middle of what it tells. The deck goes back to the night of 4 October 1957, to the steppe where
/// its rocket stands. The player turns the key and presses the button, the robot counts down, and everybody watches until it is a
/// star. Then the deck follows it into space, where Sputnik comes out of the nose. All of that happened, only not so fast, and
/// nobody stood this close.
/// </summary>
public class LaunchView : MonoBehaviour
{
    // Names of the lines in the settings of the game
    private const string NoseLine = "Nose";
    private const string KeyLine = "Key";
    private const string ButtonLine = "Button";
    private const string CountLine = "Count";
    private const string LeanLine = "Lean";
    private const string CrossLine = "Cross";
    private const string SpaceLine = "Space";
    private const string SmallLine = "Small";

    private const int CountFrom = 5;

    // In seconds
    private const float LookDuration = 2.2f;
    private const float PointDuration = 4.5f;
    private const float CountPause = 1.15f;
    private const float SilenceBefore = 1.1f;
    private const float QuietAfter = 3.4f;
    private const float SmallAfter = 1.6f;
    private const float SunriseQuiet = 2.5f;

    // In seconds after the rocket left the ground
    private const float LeanAt = 5.6f;
    private const float CrossAt = 15.4f;

    /// <summary>The robot has never been this close to a fire like that. In metres.</summary>
    private static readonly Vector3 Startled = new(0, .06f, -.12f);
    private const float StartledDuration = 1.2f;
    /// <summary>The part of that in which it goes back.</summary>
    private const float StartledRise = .16f;

    // Then all engines burn, and it hides beside the player with its eyes closed. In degrees, metres, and times for every second
    private const float HidesFrom = .7f;
    private const float HidingAngle = -52;
    private static readonly Vector3 Hidden = new(0, -.10f, .16f);
    private const float Trembling = .004f;
    private const float TremblingSpeed = 11;
    private const float HidingDuration = .5f;
    /// <summary>In seconds after the rocket left the ground: it wants to see that.</summary>
    private const float PeeksAt = 2.6f;

    private const float GustSpeed = .6f;
    private const float LeastGust = .12f;

    [SerializeField, Tooltip("Has all lines")]
    private MinigameInfo _game;

    [SerializeField, Tooltip("Above the Earth, when the sun is up")]
    private StoryLine[] _inSpace;

    [SerializeField, Tooltip("On the steppe")]
    private PaintedStopView _pad;

    [SerializeField, Tooltip("Above the dark side of the Earth")]
    private PaintedStopView _space;

    [SerializeField]
    private RocketView _rocket;

    [SerializeField]
    private RocketSmokeView _smoke;

    [SerializeField]
    private RocketSoundView _sound;

    [SerializeField]
    private LaunchBoxView _box;

    [SerializeField]
    private FirstOrbitView _orbit;

    [SerializeField, Tooltip("In the top of the rocket. The robot points at it")]
    private Transform _nose;

    [SerializeField, Tooltip("Where the robot stays above the Earth, in degrees to the right of the middle of the place")]
    private float _robotAngleInSpace = 44;

    [SerializeField, Tooltip("What the wind of the rocket brings along over the deck. It passes the player on both sides, never through their face")]
    private ParticleSystem[] _grit;

    [SerializeField, Tooltip("Crickets, until the rocket is too loud")]
    private AudioSource _night;

    [SerializeField, Range(0, 1), Tooltip("Of the music of the Earth, when the sun comes up")]
    private float _musicVolume = .7f;

    private BotController _botController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlanetModel _planetModel;
    private float _nightVolume;
    private float[] _gritRates;
    /// <summary>From 0 to 1: how hard the wind of the rocket blows here.</summary>
    private float _gust;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _planetModel = App.Get<PlanetModel>();
        _nightVolume = _night.volume;
        _gritRates = Array.ConvertAll(_grit, grit => grit.emission.rateOverTimeMultiplier);
        Blow();
        Show(_pad, false);
        Show(_space, false);
    }

    private void OnDisable()
    {
        // When the player leaves, Unity calls this first and then goes on with the coroutines once more. That would move the robot again
        StopAllCoroutines();
        _botController.Jump(Vector3.zero);
        _botController.CloseEyes(false);
    }

    private void Update()
    {
        _box.Tremble(_sound.Loudness);
        // The rocket is 36 metres away, so its wind comes later than its sound and goes on for longer
        _gust = Mathf.Lerp(_gust, _sound.Loudness, Smoothing.Step(GustSpeed));
        Blow();
        _night.volume = Mathf.MoveTowards(_night.volume, _rocket.Time < -10 ? _nightVolume : 0, Time.deltaTime * .3f);
    }

    private void Blow()
    {
        for (var i = 0; i < _grit.Length; i++)
        {
            var emission = _grit[i].emission;
            emission.rateOverTimeMultiplier = _gust > LeastGust ? _gritRates[i] * _gust : 0;
        }
    }

    /// <summary>What belongs to a place on the deck stays switched off until the player comes there.</summary>
    private static void Show(PaintedStopView stop, bool isVisible)
    {
        stop.Painting.gameObject.SetActive(isVisible);
        stop.Light.enabled = isVisible;
    }

    /// <param name="deck">Where the player stands</param>
    /// <param name="onHidden">There is nothing but clouds, so the place where they were can go</param>
    /// <param name="isAgain">The player has seen it before, so only the launch itself</param>
    public IEnumerator Play(SailingDeckView deck, Action onHidden, bool isAgain)
    {
        _minigameController.Begin(_game);
        yield return deck.GoAround(_pad, Vector3.up);
        onHidden();
        Show(_pad, true);
        _night.Play();
        _minigameController.MoveRobot(_game.RobotAngle);
        yield return deck.ComeAround(Vector3.up);

        if (!isAgain)
            yield return MeetRocket();
        yield return StartRocket();
        yield return Watch(isAgain);
        if (isAgain)
            yield break;

        yield return deck.GoAround(_space, Vector3.up);
        _pad.gameObject.SetActive(false);
        Show(_space, true);
        _minigameController.MoveRobot(_robotAngleInSpace);
        yield return _orbit.Prepare();
        yield return deck.ComeAround(Vector3.up);
        yield return VisitOrbit();
    }

    /// <summary>A player who looks in their passport misses nothing. Only a rocket that flies doesn't wait for anybody.</summary>
    private WaitWhile WaitForMenu() => new(() => _menuModel.IsOpen);

    private IEnumerator MeetRocket()
    {
        _botController.Marvel(_nose);
        yield return new WaitForSeconds(LookDuration);
        yield return WaitForMenu();
        _botController.PointAt(_nose, PointDuration);
        yield return Say(NoseLine);
    }

    private IEnumerator StartRocket()
    {
        yield return WaitForMenu();
        yield return _box.PopUp();
        // Now the robot can say again what to do
        _minigameController.SetTellingStory(false);
        AskFor(KeyLine, _box.Key);
        yield return _box.TurnKey(() => AskFor(KeyLine, _box.Key));
        // The rocket is on its own now
        _smoke.IsSteaming = false;
        _rocket.DropMast();
        yield return _box.LightUp();

        yield return _minigameController.WaitForLine();
        yield return WaitForMenu();
        AskFor(ButtonLine, _box.Button);
        yield return _box.PressButton(() => AskFor(ButtonLine, _box.Button));
        _box.LetGo();
        _minigameController.SetTellingStory(true);
        _botController.Marvel(_nose);
        for (var number = CountFrom; number > 0; number--)
        {
            yield return WaitForMenu();
            _minigameController.Tell(_game, CountLine + number);
            _box.CountDown(number - 1);
            yield return new WaitForSeconds(CountPause);
        }
    }

    private void AskFor(string line, Transform target)
    {
        _botController.PointAt(target, PointDuration);
        _minigameController.Tell(_game, line);
    }

    private IEnumerator Watch(bool isAgain)
    {
        _minigameController.FallSilent();
        yield return new WaitForSeconds(SilenceBefore);
        yield return WaitForMenu();
        _rocket.Ignite();
        _botController.Marvel(_nose);
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        StartCoroutine(FrightenRobot());

        yield return new WaitUntil(() => _rocket.Time > LeanAt);
        if (!isAgain)
            _minigameController.Tell(_game, LeanLine);
        yield return new WaitUntil(() => _rocket.Time > CrossAt);
        if (!isAgain)
            _minigameController.Tell(_game, CrossLine);
        yield return new WaitUntil(() => _rocket.IsGone);
        yield return new WaitForSeconds(QuietAfter);
        yield return WaitForMenu();
        _box.PutAway();
        if (!isAgain)
            yield return Say(SpaceLine);
    }

    /// <summary>It is as scared as the player may be, and stays with them.</summary>
    private IEnumerator FrightenRobot()
    {
        yield return StartleRobot();
        yield return new WaitUntil(() => _sound.Loudness > HidesFrom || _rocket.Time > 0);
        _minigameController.MoveRobot(HidingAngle);
        _botController.LookAt(_nose);
        _botController.CloseEyes(true);
        var hidden = 0f;
        while (_rocket.Time < LeanAt || hidden > 0)
        {
            hidden = Mathf.MoveTowards(hidden, _rocket.Time < LeanAt ? 1 : 0, Time.deltaTime / HidingDuration);
            if (_rocket.Time > PeeksAt)
                _botController.CloseEyes(false);
            // Its own way to the player: from where it hangs, and closer to them
            var toPlayer = Quaternion.LookRotation(_pad.Painting.rotation * Quaternion.Euler(0, HidingAngle, 0) * Vector3.back);
            var tremble = Trembling * _sound.Loudness * Mathf.Sin(Time.time * TremblingSpeed * 2 * Mathf.PI);
            _botController.Jump(toPlayer * (Hidden + new Vector3(tremble, tremble * .4f, 0)) * Mathf.SmoothStep(0, 1, hidden));
            yield return null;
        }

        _botController.Jump(Vector3.zero);
        _minigameController.MoveRobot(_game.RobotAngle);
        _botController.Marvel(_nose);
    }

    private IEnumerator StartleRobot()
    {
        for (var time = 0f; time < StartledDuration; time += Time.deltaTime)
        {
            _botController.Jump(Startled * Smoothing.Push(time / StartledDuration, StartledRise));
            yield return null;
        }

        _botController.Jump(Vector3.zero);
    }

    private IEnumerator VisitOrbit()
    {
        yield return WaitForMenu();
        _botController.Marvel(_orbit.Ball);
        yield return _orbit.LetGo();
        for (var i = 0; i < 3; i++)
        {
            _orbit.Voice.Play();
            yield return new WaitForSeconds(_orbit.Voice.clip.length + SmallAfter / 3);
        }

        yield return WaitForMenu();
        yield return Say(SmallLine);
        yield return WaitForMenu();
        _minigameController.PlayMusic(_planetModel.CurrentPlanetInfo.Music, _musicVolume);
        yield return _orbit.SeeSunrise();
        yield return new WaitForSeconds(SunriseQuiet);
        yield return new StoryReader(_game, _orbit.Voice).Tell(_orbit.Sputnik, _inSpace);
    }

    private WaitUntil Say(string line)
    {
        _minigameController.Tell(_game, line);
        return _minigameController.WaitForLine();
    }
}
