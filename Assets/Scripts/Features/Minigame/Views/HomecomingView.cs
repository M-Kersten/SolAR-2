using System.Collections;
using UnityEngine;

/// <summary>
/// The end of the journey, in the meadow where it began. Everybody has answered the question of Sputnik, so it comes down once
/// more, and the answers come out of the old radio: one by one, each in its own voice. After that Sputnik says its first word.
/// </summary>
public class HomecomingView : MonoBehaviour
{
    // The deck has to land first, and then the radio pops up
    private const float StartDelay = 3.8f;

    // The player hears it and sees the dot, on the left and halfway up the sky, before it comes down
    private const float RisesAt = 30;
    private const float RisingSpeed = 1.6f;
    private const float RisingBrightness = 2.6f;
    private const float ListenDuration = 5.5f;

    /// <summary>How well the radio hears something between two voices: it looks for the next one.</summary>
    private const float Searching = .35f;
    /// <summary>These moments belong to Sputnik, so nobody says anything.</summary>
    private const float QuietDuration = 2.4f;

    [SerializeField, Tooltip("Has all lines. It is not a real game")]
    private MinigameInfo _game;

    [SerializeField]
    private RadioView _radio;

    [SerializeField]
    private SatelliteView _sputnik;

    [SerializeField]
    private SkyVisitorView _visitor;

    [SerializeField, Tooltip("Who the visitor is, for the passport and the map")]
    private LandmarkInfo _guest;

    [SerializeField, Tooltip("What everybody answered. The moods are those of Sputnik, who listens. The speakers are in the radio")]
    private StoryLine[] _answers;

    [SerializeField, Tooltip("What Sputnik says to that")]
    private StoryLine[] _reply;

    [SerializeField, Tooltip("After the last line in the passport")]
    private StoryLine[] _farewell;

    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private PassportController _passportController;
    private TourModel _tourModel;
    private StoryReader _story;
    private bool _isReceiving;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();
        _passportController = App.Get<PassportController>();
        _tourModel = App.Get<TourModel>();
        _story = new StoryReader(_game, _visitor.Voice);

        _landmarkModel.OnDocked += ComeHome;
    }

    private void OnDestroy() => _landmarkModel.OnDocked -= ComeHome;

    private void ComeHome()
    {
        if (_tourModel.IsGoingHome)
            StartCoroutine(TellAnswers());
    }

    private IEnumerator TellAnswers()
    {
        yield return _minigameController.WaitForVoice(StartDelay);
        _minigameController.Begin(_game);
        _radio.SwitchOn();
        _radio.Tune(1, true);
        _sputnik.Rise(RisesAt);
        _sputnik.Speed = RisingSpeed;
        _sputnik.Brightness = RisingBrightness;
        yield return new WaitForSeconds(ListenDuration);

        _radio.Tune(Searching, false);
        yield return _visitor.Arrive(_sputnik.Direction, _sputnik.Remove);
        _passportController.Remember(_guest);
        _isReceiving = true;
        yield return _story.Tell(_visitor.Guest, _answers);
        _isReceiving = false;
        _radio.SwitchOff();
        yield return new WaitForSeconds(QuietDuration);

        yield return _story.Tell(_visitor.Guest, _reply);
        yield return new WaitForSeconds(QuietDuration);
        yield return _minigameController.FinishStory();
        yield return _story.Tell(_visitor.Guest, _farewell);
        _visitor.Guest.Relax();
        _minigameController.End();
    }

    private void Update()
    {
        if (_isReceiving)
            _radio.Tune(_minigameController.IsVoiceHeard ? 1 : Searching, false);
    }
}
