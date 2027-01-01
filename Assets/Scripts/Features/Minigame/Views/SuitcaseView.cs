using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The game "Pack the suitcase", with Venera 13. The air on Venus is hotter than an oven, and so thick that it crushes
/// almost everything. The player packs three things, and a clock shows how long Venera works with them. What doesn't help
/// tells why, and nothing is lost. After that they can pack again for Mercury, where it is all the other way around.
/// </summary>
public class SuitcaseView : MonoBehaviour
{
    // Names of the lines in the settings of the game. The answers and the tips are in SuitcaseRules
    private const string WrongPosterLine = "Wrong";
    private const string BelievedLine = "Believed";
    private const string LeadLine = "Lead";
    private const string MeltedLine = "Melted";
    private const string WhyLine = "Why";
    private const string PrivetLine = "Privet";
    private const string WaterLine = "Water";
    private const string NoWaterLine = "NoWater";
    private const string BuiltLine = "Built";
    private const string AskLine = "Ask";
    private const string ChooseLine = "Choose";
    private const string HintLine = "Hint";
    private const string TooManyLine = "TooMany";
    private const string GoLine = "Go";
    private const string BellLine = "Bell";
    private const string AirLine = "Air";
    private const string StampLine = "Stamp";
    private const string QuestionLine = "Question";
    private const string BeepLine = "Beep";
    private const string AnswerLine = "Answer";
    private const string MarinerLine = "Mariner";
    private const string NextLine = "Next";
    private const string PromiseLine = "End";
    private const string MercuryLine = "Mercury";
    private const string ChooseTwoLine = "ChooseTwo";
    private const string TooManyForMercuryLine = "TooManyForMercury";

    private const string Curious = "Curious";
    private const string Greeting = "Hello";
    private const string Happy = "Happy";
    private const string Surprised = "Surprised";
    private const string Grumpy = "Grumpy";
    private const string Listening = "Listen";

    /// <summary>The key goes down and comes back up in this time.</summary>
    private const float KeyPressTime = .3f;
    // First the fright, then the grumbling
    private const float FrightTime = 1.4f;
    // The clock runs slowly at first, so every minute counts
    private const float SecondsBeforeClock = .5f;
    private const float SecondsPerMinute = .11f;

    private const int Hops = 2;
    private const float HopHeight = .06f;
    private const float HopDuration = .24f;
    private const int DustOfHop = 14;
    private const float CatchVibration = .35f;
    private const float CatchVibrationDuration = .05f;
    private const float SecondsToBell = 3.6f;
    private const float SecondsAfterBell = 4.2f;
    private const float SqueezeDuration = 1.1f;
    private const int SqueezeSwings = 3;
    private const float SqueezeSpring = .4f;
    // Compared to its size: wider and lower
    private static readonly Vector3 Squeeze = new(.08f, -.14f, .08f);

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("What Venera tells after the game when the player points at it, one after the other")]
    private GuestStory[] _stories;

    [SerializeField, Tooltip("Venera, right next to the player")]
    private LandmarkView _landmark;

    [SerializeField, Tooltip("The place where Venera works. The player lands somewhere else, and sees it in the distance")]
    private LandmarkInfo _home;

    [SerializeField]
    private SpacecraftView _venera;

    [SerializeField]
    private LeadSpoonView _spoon;

    [SerializeField]
    private TravelCaseView _case;

    [SerializeField]
    private TravelThingView[] _things;

    [SerializeField]
    private WorkClockView _clock;

    [SerializeField]
    private MachineKey _goKey;

    [SerializeField]
    private PropWords _goWords;

    [SerializeField]
    private AudioSource _rightSound;

    [SerializeField]
    private AudioSource _wrongSound;

    [SerializeField]
    private AudioSource _bellSound;

    [SerializeField, Tooltip("Around the feet of Venera when it hops")]
    private ParticleSystem _dust;

    [SerializeField, Tooltip("The question of Sputnik, in beeps")]
    private AudioSource _sputnikSound;

    /// <summary>On Venera or on their way, in the order in which the player chose them.</summary>
    private readonly List<TravelThing> _packed = new();
    private BotModel _botModel;
    private ExplanationController _explanationController;
    private GuideController _guideController;
    private MenuModel _menuModel;
    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private int _places;
    private int _toldStories;
    private bool _hasMet;
    private bool _isWon;
    private bool _isPacking;
    /// <summary>The player chose something, so there is no need to explain any more.</summary>
    private bool _hasStarted;
    private bool _isTellingStory;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _explanationController = App.Get<ExplanationController>();
        _guideController = App.Get<GuideController>();
        _menuModel = App.Get<MenuModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();

        _landmarkModel.OnMet += Meet;
        _landmarkModel.OnTravelled += Leave;
        _landmarkModel.OnArrived += ComeToVenera;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _spoon.OnTaken += TakeSpoon;
        _goKey.OnPressed += Go;
        foreach (var thing in _things)
        {
            thing.OnChosen += Choose;
            thing.OnCaught += Catch;
        }
    }

    private void Start()
    {
        foreach (var thing in _things)
            thing.ShowName(_game);
        _goWords.Show();
        UpdateGoKey();
        Tell(ReadPoster());
    }

    private void OnDestroy()
    {
        _landmarkModel.OnMet -= Meet;
        _landmarkModel.OnTravelled -= Leave;
        _landmarkModel.OnArrived -= ComeToVenera;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    // --- The story ---

    private void Tell(IEnumerator story)
    {
        StopAllCoroutines();
        _isTellingStory = false;
        StartCoroutine(story);
    }

    /// <summary>The robot has just read its poster when the player looks around.</summary>
    private IEnumerator ReadPoster()
    {
        yield return new WaitForSeconds(_planetModel.CurrentPlanetInfo.PlanetWelcomeDialog.Duration);
        yield return WaitForAnswer();
        yield return new WaitForSeconds(Say(WrongPosterLine));
        yield return WaitForAnswer();
        yield return new WaitForSeconds(Say(BelievedLine));
        yield return WaitForAnswer();
        Say(LeadLine);
        _guideController.GiveTime();
    }

    /// <summary>
    /// The robot can't ask to travel and tell something else at the same time. And while the player reads a lesson, that is
    /// what it tells.
    /// </summary>
    private WaitWhile WaitForAnswer() => new(() => _landmarkModel.Invited != null || _menuModel.IsOpen);

    private WaitWhile WaitForMenu() => new(() => _menuModel.IsOpen);

    /// <summary>The player goes to see something else. Everything stays as it is until they come back.</summary>
    private void Leave(Vector3 ground)
    {
        StopAllCoroutines();
        _isTellingStory = false;
    }

    /// <summary>The first time the robot takes the suitcase along, with the spoon on it. After that it stays here.</summary>
    private void ComeToVenera()
    {
        if (_landmarkModel.Current.Info != _home)
            return;

        _case.transform.SetParent(_landmark.transform.parent, false);
        // A player who left while it was talking. Before they meet it does what it likes anyway
        if (_hasMet)
            _venera.Relax();
    }

    private void TakeSpoon() => Tell(MeltLead());

    /// <summary>
    /// This is a part of the game already: a hand with a spoon easily points at Venera, and then they would meet too early.
    /// </summary>
    private IEnumerator MeltLead()
    {
        _minigameController.Begin(_game);
        yield return new WaitForSeconds(_spoon.TimeToMelt);
        yield return new WaitForSeconds(Say(MeltedLine));
        yield return new WaitForSeconds(Say(WhyLine));
        _minigameController.End();
        _spoon.PutBack();
    }

    private void Meet(LandmarkView landmark)
    {
        if (landmark != _landmark)
            return;

        if (!_hasMet)
        {
            _hasMet = true;
            Tell(PackForVenus());
        }
        else if (_isWon && !_isTellingStory)
            Tell(TellStory(_stories[_toldStories++ % _stories.Length]));
    }

    private IEnumerator PackForVenus()
    {
        _minigameController.Begin(_game);
        _spoon.PackAway(_botModel.Backpack.position);
        _venera.Feel(Greeting);
        yield return new WaitForSeconds(_landmark.Info.WelcomeDialog.Duration);
        yield return _case.Open();

        LetPlayerPack(SuitcaseRules.PlacesToVenus);
        yield return Chat(() => VeneraSays(PrivetLine, Greeting));
        if (_passportModel.HasVisited(PlanetName.Mars))
            yield return Chat(() => Say(WaterLine), () => VeneraSays(NoWaterLine, Grumpy));
        yield return Chat(
            () => VeneraSays(BuiltLine, Happy),
            () => VeneraSays(AskLine, Curious),
            () => VeneraSays(ChooseLine, Curious),
            () => Say(HintLine));

        while (true)
        {
            yield return WaitForGo();
            var trip = SuitcaseRules.GoToVenus(_packed);
            yield return new WaitForSeconds(VeneraSays(GoLine, Happy));
            yield return Work(trip.Minutes);
            if (trip.IsRight)
            {
                yield return Celebrate(trip);
                break;
            }

            yield return Learn(trip);
            _clock.Rewind();
            LetPlayerPack(SuitcaseRules.PlacesToVenus);
        }

        yield return new WaitForSeconds(Say(AirLine));
        yield return _explanationController.TellMore(_game.DialogOf(AirLine), _venera.Mouth);
        yield return new WaitForSeconds(VeneraSays(StampLine, Greeting));
        yield return new WaitForSeconds(Say(PromiseLine));
        yield return AskForSputnik();

        // Not earlier: a story of Venera would stop this one, before the player can choose to go on
        _isWon = true;
        _landmark.SpeaksForItself = true;
        _minigameController.End();
        OfferMercury();
    }

    /// <summary>The question that the player came with, and where to ask it next.</summary>
    private IEnumerator AskForSputnik()
    {
        yield return new WaitForSeconds(Say(QuestionLine));
        _venera.Feel(Listening);
        _sputnikSound.Play();
        yield return new WaitForSeconds(_sputnikSound.clip.length + DialogItem.Silence);
        yield return new WaitForSeconds(VeneraSays(BeepLine, Listening));
        yield return new WaitForSeconds(VeneraSays(AnswerLine, Happy));
        yield return _minigameController.WriteAnswer();
        yield return new WaitForSeconds(VeneraSays(MarinerLine, Grumpy));
        yield return new WaitForSeconds(VeneraSays(NextLine, Greeting));
    }

    /// <summary>
    /// The player doesn't have to, so nobody says anything about it. Pointing at anything in the suitcase is a yes.
    /// </summary>
    private void OfferMercury()
    {
        foreach (var thing in _things)
            thing.Offer();
        _venera.Relax();
    }

    private IEnumerator PackForMercury()
    {
        _minigameController.Begin(_game);
        _venera.Feel(Curious);
        foreach (var thing in _things)
        {
            thing.Withdraw();
            thing.ShowName(_game);
            if (thing.IsWorn)
                TakeOff(thing);
        }

        _clock.Rewind();
        yield return WaitForFlights();
        LetPlayerPack(SuitcaseRules.PlacesToMercury);
        yield return Chat(() => Say(MercuryLine), () => VeneraSays(ChooseTwoLine, Curious));
        while (true)
        {
            yield return WaitForGo();
            var trip = SuitcaseRules.GoToMercury(_packed);
            if (trip.IsRight)
            {
                yield return Celebrate(trip);
                break;
            }

            yield return Learn(trip);
            LetPlayerPack(SuitcaseRules.PlacesToMercury);
        }

        _minigameController.End();
        OfferMercury();
    }

    /// <summary>The clock runs for as long as Venera works.</summary>
    private IEnumerator Work(int minutes)
    {
        if (minutes < SuitcaseRules.BuiltFor)
        {
            yield return _clock.RunTo(minutes, SecondsBeforeClock + minutes * SecondsPerMinute);
            yield break;
        }

        yield return _clock.RunTo(SuitcaseRules.BuiltFor, SecondsToBell);
        _bellSound.Play();
        yield return new WaitForSeconds(VeneraSays(BellLine, Surprised));
        _venera.Feel(Happy);
        yield return _clock.RunTo(minutes, SecondsAfterBell);
        _bellSound.Play();
    }

    private IEnumerator Celebrate(PackedTrip trip)
    {
        _rightSound.Play();
        // As fast as things fall on Venus. It weighs a lot, so it doesn't get far
        var venera = _venera.transform;
        venera.DOLocalJump(venera.localPosition, HopHeight, Hops, Hops * HopDuration).SetEase(Ease.Linear).SetLink(gameObject);
        StartCoroutine(LandInDust());
        yield return new WaitForSeconds(VeneraSays(trip.Answer, Happy));
        yield return new WaitForSeconds(Say(trip.Tip));
    }

    /// <summary>What doesn't help comes back, so there is room to try something else.</summary>
    private IEnumerator Learn(PackedTrip trip)
    {
        _wrongSound.Play();
        if (trip.IsCrushed)
            _venera.transform.DOPunchScale(Vector3.Scale(Squeeze, _venera.transform.localScale), SqueezeDuration, SqueezeSwings, SqueezeSpring).SetLink(_venera.gameObject);

        var ready = VeneraSays(trip.Answer, Surprised);
        yield return new WaitForSeconds(FrightTime);
        _venera.Feel(Grumpy);
        yield return new WaitForSeconds(ready - FrightTime);

        var wrong = _things.Single(thing => thing.Thing == trip.GivesBack);
        TakeOff(wrong);
        if (trip.IsLearned)
            wrong.ShowLearned(_game);
        _venera.Feel(Curious);
        Say(trip.Tip);
    }

    private IEnumerator TellStory(GuestStory story)
    {
        _isTellingStory = true;
        foreach (var line in story.Lines)
        {
            yield return WaitForMenu();
            yield return new WaitForSeconds(VeneraSays(line.Line, line.Mood));
        }

        _isTellingStory = false;
        _venera.Relax();
    }

    // --- Packing ---

    private void LetPlayerPack(int places)
    {
        _places = places;
        _isPacking = true;
        _hasStarted = false;
        foreach (var thing in _things)
            thing.Offer();
        UpdateGoKey();
    }

    private void Choose(TravelThingView thing)
    {
        _hasStarted = true;
        if (!_isPacking)
        {
            Tell(PackForMercury());
            return;
        }

        if (thing.IsWorn)
            TakeOff(thing);
        else if (_packed.Count < _places)
            PutOn(thing);
        else
        {
            _wrongSound.Play();
            VeneraSays(_places == SuitcaseRules.PlacesToVenus ? TooManyLine : TooManyForMercuryLine, Curious);
            thing.Offer();
        }

        UpdateGoKey();
    }

    private void PutOn(TravelThingView thing)
    {
        _packed.Add(thing.Thing);
        if (thing.Grip.Length > 0)
            _venera.Hold(thing.Grip);
        MakeRoom();
        thing.PutOn();
    }

    /// <summary>After every hop. The air is so thick that the dust hardly gets away.</summary>
    private IEnumerator LandInDust()
    {
        _dust.transform.position = _venera.transform.position;
        for (var i = 0; i < Hops; i++)
        {
            yield return new WaitForSeconds(HopDuration);
            _dust.Emit(DustOfHop);
        }
    }

    private void Catch(TravelThingView thing)
    {
        _venera.Nudge(_venera.transform.position - thing.transform.position);
        _playerRig.Vibrate(CatchVibration, CatchVibrationDuration);
    }

    private void TakeOff(TravelThingView thing)
    {
        _packed.Remove(thing.Thing);
        if (thing.Grip.Length > 0)
            _venera.Hold(null);
        MakeRoom();
        thing.TakeOff();
    }

    private void MakeRoom()
    {
        foreach (var thing in _things)
            thing.MakeRoom(_packed);
    }

    private void Go()
    {
        _isPacking = false;
        foreach (var thing in _things)
            thing.Withdraw();
        // It still finishes its movement
        _goKey.Rest(false, false);
        UpdateGoButton();
        // The hint was about packing
        _minigameController.FallSilent();
    }

    private void OnMenuChanged(MenuScreen screen) => UpdateGoButton();

    /// <summary>The key works with exactly enough things, and then its lamp is on.</summary>
    private void UpdateGoKey()
    {
        var isReady = _isPacking && _packed.Count == _places;
        _goKey.Prepare(isReady);
        _goKey.Rest(false, isReady);
        UpdateGoButton();
    }

    /// <summary>Also when it doesn't work yet. Otherwise pressing it would choose what lies behind it.</summary>
    private void UpdateGoButton() => _goKey.SetEnabled(_isPacking && !_menuModel.IsOpen);

    private IEnumerator WaitForGo()
    {
        yield return new WaitWhile(() => _isPacking);
        yield return new WaitForSeconds(KeyPressTime);
        // On the way there is nothing to press
        UpdateGoKey();
        yield return WaitForFlights();
    }

    private WaitWhile WaitForFlights() => new(() => _things.Any(thing => thing.IsFlying));

    // --- Talking ---

    /// <summary>One line after the other, until the player starts packing.</summary>
    private IEnumerator Chat(params Func<float>[] lines)
    {
        foreach (var line in lines)
        {
            yield return WaitForMenu();
            if (_hasStarted)
                yield break;

            for (var end = Time.time + line(); Time.time < end && !_hasStarted;)
                yield return null;
        }
    }

    private float Say(string line)
    {
        _minigameController.Tell(_game, line);
        return _game.DialogOf(line).Duration;
    }

    private float VeneraSays(string line, string mood)
    {
        _venera.Feel(mood);
        return _minigameController.Say(_game, line, _venera.Mouth);
    }
}
