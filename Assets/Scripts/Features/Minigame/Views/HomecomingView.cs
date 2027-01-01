using System.Collections;
using UnityEngine;

/// <summary>
/// The end of the journey, in the meadow where it began. Everybody has answered the question of Sputnik, so it comes down once
/// more. It becomes night, and with every answer a spark leaves the old radio and flies up into the sky. There it becomes the one who
/// answered, made of stars. After that Sputnik says its first word, and the last place in the sky is for the player.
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
    /// <summary>The player sees themselves in the sky, and can try what that does.</summary>
    private const float PlayDuration = 7;
    /// <summary>The whole sky at the end. It is only loaded when it is needed.</summary>
    private const string Sky = "Places/Earth_Night";
    /// <summary>At night: degrees to the right of straight ahead, and above the horizon.</summary>
    private static readonly Vector2 WayUpAtNight = new(-66, 47);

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

    [SerializeField, Tooltip("Where the sparks leave, on the radio")]
    private Transform _sparks;

    [SerializeField, Tooltip("The place that leads back up. In the evening that is a cloud. At night somebody hangs there, so it goes higher")]
    private Transform _wayUp;

    [SerializeField, Tooltip("A loop, from the moment that it becomes night")]
    private AudioClip _music;

    [SerializeField, Range(0, 1), Tooltip("While nobody says anything")]
    private float _musicVolume = .8f;

    [SerializeField, Tooltip("What the robot says when it becomes night")]
    private StoryLine[] _opening;

    [SerializeField, Tooltip("What everybody answered. The moods are those of Sputnik, who listens. The speakers are in the sky")]
    private StoryLine[] _answers;

    [SerializeField, Tooltip("What Sputnik says to that")]
    private StoryLine[] _reply;

    [SerializeField, Tooltip("After the last line in the passport: there is still a place in the sky")]
    private StoryLine[] _invitation;

    [SerializeField, Tooltip("When the player has that place")]
    private StoryLine[] _welcome;

    [SerializeField, Tooltip("The very last words")]
    private StoryLine[] _farewell;

    private LandmarkModel _landmarkModel;
    private MenuController _menuController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PassportController _passportController;
    private TourModel _tourModel;
    private StoryReader _story;
    private ResourceRequest _loading;
    private NightSkyView _sky;
    private bool _isReceiving;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _passportController = App.Get<PassportController>();
        _tourModel = App.Get<TourModel>();
        _story = new StoryReader(_game, _visitor.Voice);

        _landmarkModel.OnDocked += ComeHome;
        if (_tourModel.IsGoingHome)
            _loading = Resources.LoadAsync<NightSkyView>(Sky);
    }

    private void OnDestroy()
    {
        _landmarkModel.OnDocked -= ComeHome;
    }

    private void ComeHome()
    {
        if (!_tourModel.IsGoingHome)
            return;

        // Who went away in the middle of it hears it from the start
        Stop();
        if (_sky != null)
            Destroy(_sky.gameObject);
        StartCoroutine(TellAnswers());
    }

    /// <summary>Without Sputnik there is nobody to tell it to.</summary>
    private void Stop()
    {
        StopAllCoroutines();
        _isReceiving = false;
    }

    private IEnumerator TellAnswers()
    {
        yield return _minigameController.WaitForLine(StartDelay);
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
        yield return _loading;
        var sky = _sky = Instantiate((NightSkyView)_loading.asset, transform.parent, false);
        sky.Open(GetComponentInParent<PaintedStopView>());
        _wayUp.localPosition = Quaternion.Euler(-WayUpAtNight.y, WayUpAtNight.x, 0) * Vector3.forward * _wayUp.localPosition.magnitude;
        _minigameController.PlayMusic(_music, _musicVolume);
        var nightfall = StartCoroutine(sky.FallNight());
        yield return _story.Tell(_visitor.Guest, _opening);
        yield return nightfall;

        _isReceiving = true;
        foreach (var answer in _answers)
            yield return Receive(answer, sky);
        _isReceiving = false;
        _radio.SwitchOff();
        yield return new WaitForSeconds(QuietDuration);

        yield return _story.Tell(_visitor.Guest, _reply);
        yield return sky.BeepTogether();
        yield return _minigameController.FinishStory();

        // Who points at the empty place doesn't have to wait for the words
        sky.ShowEmptyPlace();
        var invitation = StartCoroutine(_story.Tell(_visitor.Guest, _invitation));
        yield return sky.WelcomePlayer(_visitor.Guest);
        yield return invitation;

        // And who waves doesn't have to wait for them either
        var celebration = StartCoroutine(sky.Celebrate());
        yield return _story.Tell(_visitor.Guest, _welcome);
        yield return celebration;
        yield return new WaitForSeconds(PlayDuration);
        yield return _story.Tell(_visitor.Guest, _farewell);
        _visitor.Guest.Relax();
        sky.GiveBackBeams();
        _minigameController.End();

        // Somebody may just look in the passport
        yield return new WaitUntil(() => _menuController.CanPause && !_menuModel.IsOpen);
        _menuController.OpenNextTrip();
    }

    /// <summary>Who answers comes up in the sky first, and stays there.</summary>
    private IEnumerator Receive(StoryLine answer, NightSkyView sky)
    {
        var friend = sky.FriendWith(answer.Line);
        yield return sky.Launch(friend, _sparks.position, _visitor.Guest);
        answer.Speaker = friend.Mouth;
        friend.Talk(true);
        yield return _story.Tell(_visitor.Guest, new[] { answer });
        friend.Talk(false);
        sky.Listen(_visitor.Guest);
    }

    private void Update()
    {
        if (_isReceiving)
            _radio.Tune(_minigameController.IsVoiceHeard ? 1 : Searching, false);
    }
}
