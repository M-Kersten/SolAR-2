using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The game "Follow the lost river", with the rover Curiosity. Water can't stay on Mars today, but round pebbles show that a
/// river once ran here. At every stop Curiosity cleans three stones, and the player chooses the one that water made. A wrong
/// stone tells something too, and nothing is lost. Every right one brings the river back, and opens the way to the next stop.
/// </summary>
[RequireComponent(typeof(CraterView))]
public class RiverView : MonoBehaviour
{
    // Names of the lines in the settings of the game
    private const string MugLine = "Mug";
    private const string BoilsLine = "Boils";
    private const string GoneLine = "Gone";
    private const string WhyLine = "Why";
    private const string HelloLine = "Hello";
    private const string LostLine = "Lost";
    private const string HelpLine = "Help";
    private const string LaterLine = "Later";
    private const string SurpriseLine = "Surprise";
    private const string BlueLine = "Blue";
    private const string StampLine = "Stamp";
    private const string CodeLine = "Code";
    private const string BeepsLine = "Beeps";
    private const string MorseLine = "Morse";
    private const string BirthdayLine = "Birthday";
    private const string ThanksLine = "Thanks";
    private const string QuestionLine = "Question";
    private const string AnswerLine = "Sputnik";

    private const string Working = "Working";
    private const string Curious = "Curious";
    private const string Surprised = "Surprised";
    private const string Happy = "Happy";
    private const string Greeting = "Greeting";
    private const string Lonely = "Lonely";

    // The robot first says where the player is
    private const float ExplainDelay = 5.5f;
    private const float WelcomeDelay = 4.6f;
    private const float BackDelay = 3;
    // Seconds after the player took the mug
    private const float BoilsDelay = 1.5f;
    private const float GoneDelay = 8.1f;
    private const float FrightTime = .6f;
    private const float AimTime = .65f;
    private const float LookAtHoleTime = 2.6f;

    /// <summary>Why the player goes to Venus next: Venera 13 speaks Russian.</summary>
    private static readonly string[] NextLines = { "Russian", "Venera" };

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("In the order of the river. The first one is where the player lands")]
    private CraterStop[] _stops;

    [SerializeField, Tooltip("What Curiosity tells after the game: names of lines, and the mood that goes with them")]
    private RoverStory[] _stories;

    [SerializeField]
    private CuriosityView _rover;

    [SerializeField, Tooltip("On Curiosity")]
    private PatientButton _roverButton;

    [SerializeField]
    private LaserView _laser;

    [SerializeField]
    private ColdWaterView _mug;

    [SerializeField]
    private WheelStampView _stamp;

    [SerializeField]
    private AudioSource _rightSound;

    [SerializeField]
    private AudioSource _wrongSound;

    [SerializeField]
    private AudioSource _morseSound;

    private CraterView _crater;
    private ExplanationController _explanationController;
    private GuideController _guideController;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private MinigameModel _minigameModel;
    private PlanetModel _planetModel;
    private Coroutine _story;
    private DustyStoneView _chosen;
    /// <summary>Where Curiosity is. Its landmark goes along with it, so the ones before that are closed.</summary>
    private int _roverStop = 1;
    /// <summary>How far the river came. The player can travel until there.</summary>
    private int _lastOpenStop = 1;
    private int _toldStories;
    private bool _hasMet;
    private bool _isRoverOffered;
    private bool _isWon;

    private CraterStop Here => _crater.StopOf(_landmarkModel.Current);
    private CraterStop RoverStop => _stops[_roverStop];

    private void Awake()
    {
        _crater = GetComponent<CraterView>();
        _explanationController = App.Get<ExplanationController>();
        _guideController = App.Get<GuideController>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();
        _minigameModel = App.Get<MinigameModel>();
        _planetModel = App.Get<PlanetModel>();

        // Before the signs look for a place, because they stay out of the way of what the player can point at
        _planetModel.OnSpawnedOnPlanet += OpenPlaces;
        _landmarkModel.OnTravelled += Travel;
        _landmarkModel.OnArrived += Arrive;
        _landmarkModel.OnInvitedChanged += OnInvited;
        _mug.OnTaken += TakeMug;
        _roverButton.OnChosen += PointAtRover;
        foreach (var stone in _stops.SelectMany(stop => stop.Stones))
            stone.OnChosen += Choose;
    }

    private void Start()
    {
        _rover.StandAt(RoverStop);
        Tell(Explain());
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= OpenPlaces;
        _landmarkModel.OnTravelled -= Travel;
        _landmarkModel.OnArrived -= Arrive;
        _landmarkModel.OnInvitedChanged -= OnInvited;
    }

    // --- Travelling ---

    private void OpenPlaces(Vector3 ground) => OpenPlaces();

    /// <summary>Where the player landed, where Curiosity is, and the next stop when the river ran there.</summary>
    private void OpenPlaces()
    {
        for (var i = 1; i < _stops.Length; i++)
            _stops[i].Landmark.gameObject.SetActive(i >= _roverStop && i <= _lastOpenStop);

        var current = _landmarkModel.Current != null ? _landmarkModel.Current : _stops[0].Landmark;
        _landmarkController.ComeNear(current, _crater.Landmarks.Where(landmark => landmark.gameObject.activeSelf).ToArray());
    }

    /// <summary>It is dark now, so everything can move.</summary>
    private void Travel(Vector3 ground)
    {
        StopStory();
        _stamp.Hide();
        var stop = Array.IndexOf(_stops, Here);
        if (stop > _roverStop)
        {
            // Curiosity comes along
            _roverStop = stop;
            _rover.StandAt(RoverStop);
        }

        OpenPlaces();
        _crater.StandAt(Here);
        _crater.FaceStop();
        if (stop == 0)
            _mug.Fill();
    }

    /// <summary>At the places on the side <see cref="SightsView"/> tells what there is to see.</summary>
    private void Arrive()
    {
        var stop = Array.IndexOf(_stops, Here);
        if (stop >= 0)
            Tell(stop == 0 ? Explain() : Visit(Here));
    }

    // --- The story. It can stop at every yield, when the player travels. The stops remember how far the player is ---

    private void Tell(IEnumerator story)
    {
        StopStory();
        _story = StartCoroutine(story);
    }

    private void StopStory()
    {
        if (_story != null)
            StopCoroutine(_story);

        _laser.Stop();
        _rover.LookAt(null);
        _isRoverOffered = false;
        _roverButton.Withdraw();
        WithdrawStones();
    }

    private IEnumerator Explain()
    {
        yield return _minigameController.WaitForLine(ExplainDelay);
        yield return WaitForAnswer();
        Say(MugLine);
        _guideController.GiveTime();
    }

    private void TakeMug()
    {
        // The robot can already have asked to go on
        _landmarkController.Decline();
        Tell(ShowThinAir());
    }

    private IEnumerator ShowThinAir()
    {
        yield return new WaitForSeconds(BoilsDelay);
        Say(BoilsLine);
        yield return new WaitForSeconds(GoneDelay);
        Say(GoneLine);
        yield return _minigameController.WaitForLine();
        _mug.PutBack();
        yield return _explanationController.TellMore(_game.DialogOf(GoneLine), _rover.Mouth);
        if (_isWon)
            yield break;

        Say(WhyLine);
        yield return _minigameController.WaitForLine();
        _landmarkController.Invite(RoverStop.Landmark);
    }

    private IEnumerator Visit(CraterStop stop)
    {
        _chosen = null;
        if (!_hasMet)
            yield return Meet();
        else
            yield return _minigameController.WaitForLine(BackDelay);

        if (!stop.IsClean)
            yield return CleanStones(stop);
        if (!stop.IsSolved)
            yield return AskWhichOne(stop);

        if (stop != _stops[^1])
            yield return FollowRiver(stop);
        else if (!_isWon)
            yield return FindLake(stop);
        else
            OfferRover();
    }

    private IEnumerator Meet()
    {
        // The player can also start right away
        foreach (var stone in RoverStop.Stones)
            stone.Offer();

        yield return WaitOrChoose(WelcomeDelay);
        if (_chosen == null)
        {
            _rover.Feel(Greeting);
            yield return WaitOrChoose(RoverSays(HelloLine));
        }

        if (_chosen == null)
        {
            _rover.Feel(Curious);
            yield return WaitOrChoose(RoverSays(LostLine));
        }

        if (_chosen == null)
        {
            Say(HelpLine);
            yield return WaitOrChoose(_game.DialogOf(HelpLine).Duration);
        }

        _hasMet = true;
    }

    private IEnumerator CleanStones(CraterStop stop)
    {
        var ready = _chosen == null ? RoverSays(LineOf(stop, "Arrive")) : 0;
        while (!stop.IsClean)
        {
            yield return WaitForStone(stop.Stones.Where(stone => !stone.IsClean));
            // Pointing at the first stone is saying yes to the game
            if (_minigameModel.Current != _game)
                _minigameController.Begin(_game);
            ready = 0;
            yield return Clean(_chosen, time => ready = time);
        }

        yield return new WaitForSeconds(ready);
    }

    private IEnumerator Clean(DustyStoneView stone, Action<float> tellReadingTime)
    {
        _rover.Feel(Curious);
        _rover.LookAt(stone.HitPlace);
        yield return new WaitForSeconds(AimTime);
        yield return _laser.Shoot(_rover, stone);
        stone.ShowClean(_game);
        _rover.LookAt(null);
        _rover.Feel(Happy);
        tellReadingTime(RoverSays(stone.SayLine));
        _chosen = null;
    }

    private IEnumerator AskWhichOne(CraterStop stop)
    {
        var ask = LineOf(stop, "Ask");
        _rover.Feel(Curious);
        Say(ask);
        var isFirstTime = true;
        var isAskedAgain = true;
        var askAgainAt = 0f;
        while (true)
        {
            _chosen = null;
            foreach (var stone in stop.Stones.Where(stone => !stone.IsAnswered))
                stone.Offer(isFirstTime);
            isFirstTime = false;
            while (_chosen == null)
            {
                yield return null;
                if (isAskedAgain || Time.time < askAgainAt)
                    continue;

                isAskedAgain = true;
                Say(ask);
            }

            var answer = _chosen;
            answer.ShowAnswer(_game);
            (answer.IsRight ? _rightSound : _wrongSound).Play();
            _rover.Feel(answer.IsRight ? Happy : Surprised);
            var ready = RoverSays(answer.AnswerLine);
            if (answer.IsRight)
            {
                yield return new WaitForSeconds(ready);
                yield return _explanationController.TellMore(_game.DialogOf(answer.AnswerLine), _rover.Mouth);
                yield break;
            }

            yield return new WaitForSeconds(FrightTime);
            _rover.Feel(Curious);
            isAskedAgain = false;
            askAgainAt = Time.time + ready;
        }
    }

    private IEnumerator FollowRiver(CraterStop stop)
    {
        var next = Array.IndexOf(_stops, stop) + 1;
        if (_lastOpenStop < next)
        {
            Say(LineOf(stop, "Fact"));
            yield return _minigameController.WaitForLine();
            Say(LineOf(stop, "Vision"));
            foreach (var stone in stop.Stones)
                stone.RemoveTag();
            yield return _crater.BringRiver();
            yield return _minigameController.WaitForLine();
            if (next == 2)
            {
                Say(SurpriseLine);
                yield return _minigameController.WaitForLine();
            }

            _lastOpenStop = next;
            OpenPlaces();
        }

        _rover.Stay();
        _landmarkController.Invite(_stops[next].Landmark);
        yield return WaitForAnswer();
        // Not now. That is fine too
        RoverSays(LaterLine);
        OfferRover();
    }

    private IEnumerator FindLake(CraterStop stop)
    {
        if (!_crater.IsEvening)
        {
            var mud = stop.Stones.Single(stone => stone.IsRight);
            _rover.Feel(Working);
            _rover.LookAt(mud.HolePlace);
            RoverSays(LineOf(stop, "Fact"));
            yield return _laser.Drill(mud);
            yield return _minigameController.WaitForLine(LookAtHoleTime);
            _rover.LookAt(null);

            _rover.Feel(Happy);
            Say(LineOf(stop, "Vision"));
            foreach (var stone in stop.Stones)
                stone.RemoveTag();
            yield return _crater.FillLake();
            yield return _minigameController.WaitForLine();
            Say(BlueLine);
            yield return _minigameController.WaitForLine();
        }

        var ahead = stop.transform.forward;
        _rover.Feel(Greeting);
        RoverSays(StampLine);
        yield return _stamp.ShowPage(ahead);
        yield return new WaitForSeconds(1.7f);
        yield return _stamp.Roll();
        yield return _minigameController.WaitForLine();
        Say(CodeLine);
        yield return _minigameController.WaitForLine();
        _morseSound.Play();
        yield return new WaitForSeconds(_morseSound.clip.length + DialogItem.Silence);
        _rover.Feel(Working);
        yield return new WaitForSeconds(RoverSays(BeepsLine));
        Say(MorseLine);
        yield return _minigameController.WaitForLine();

        // Something personal, because now they are friends. After that the robot has something to tell too
        _stamp.PutAway();
        _rover.Feel(Lonely);
        yield return new WaitForSeconds(RoverSays(BirthdayLine));
        _rover.Feel(Happy);
        yield return new WaitForSeconds(RoverSays(ThanksLine));
        _rover.Stay();
        yield return _minigameController.TellStory(_game);

        // The question that the player came with
        Say(QuestionLine);
        yield return new WaitForSeconds(_game.DialogOf(QuestionLine).Duration);
        yield return RoverTells(AnswerLine);
        yield return _minigameController.WriteAnswer();
        // In the demo they go home after this
        if (!Edition.IsDemo)
            yield return RoverTells(NextLines);

        _rover.Stay();
        _isWon = true;
        _minigameController.End();
        OfferRover();
    }

    /// <summary>Lines that Curiosity can also tell later, when the player points at it.</summary>
    private IEnumerator RoverTells(params string[] lines)
    {
        foreach (var story in _stories.Where(story => lines.Contains(story.Line)))
        {
            _rover.Feel(story.Mood);
            yield return new WaitForSeconds(RoverSays(story.Line));
        }
    }

    // --- Pointing ---

    private void Choose(DustyStoneView stone)
    {
        _chosen = stone;
        WithdrawStones();
    }

    /// <summary>The ones at other stops are not there.</summary>
    private void WithdrawStones()
    {
        foreach (var stone in _stops.SelectMany(stop => stop.Stones).Where(stone => stone.isActiveAndEnabled))
            stone.Withdraw();
    }

    private void OfferRover()
    {
        _isRoverOffered = true;
        _roverButton.Offer(true);
    }

    private IEnumerator WaitForStone(IEnumerable<DustyStoneView> stones)
    {
        if (_chosen != null)
            yield break;

        foreach (var stone in stones)
            stone.Offer();
        yield return new WaitUntil(() => _chosen != null);
    }

    private IEnumerator WaitOrChoose(float duration)
    {
        for (var end = Time.time + duration; (Time.time < end || _minigameController.IsTalking) && _chosen == null;)
            yield return null;
    }

    /// <summary>Not in the middle of a question of the robot.</summary>
    private WaitWhile WaitForAnswer() => new(() => _landmarkModel.Invited != null);

    /// <summary>The robot asks something, so Curiosity waits.</summary>
    private void OnInvited()
    {
        if (_landmarkModel.Invited != null)
            _roverButton.Withdraw();
        else if (_isRoverOffered)
            _roverButton.Offer(true);
    }

    private void PointAtRover()
    {
        if (!_isWon)
        {
            // The player is ready to go on
            Tell(FollowRiver(RoverStop));
            return;
        }

        Tell(TellStory(_stories[_toldStories++ % _stories.Length]));
    }

    private IEnumerator TellStory(RoverStory story)
    {
        _rover.Feel(story.Mood);
        yield return new WaitForSeconds(RoverSays(story.Line));
        _rover.Stay();
        OfferRover();
    }

    // --- Talking ---

    private void Say(string line) => _minigameController.Tell(_game, line);

    private float RoverSays(string line) => _minigameController.Say(_game, line, _rover.Mouth);

    private static string LineOf(CraterStop stop, string moment) => $"{stop.Name}_{moment}";
}

[Serializable]
public class RoverStory
{
    public string Line;
    [Tooltip("From the text file of Curiosity")]
    public string Mood;
}
