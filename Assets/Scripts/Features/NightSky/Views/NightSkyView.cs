using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// The sky at the end of the journey. It becomes night, and everybody who answered the question gets a place among the stars. The last
/// empty place is for the player. A thread of light goes through all of them, because it is one story. All of this belongs to the evening
/// meadow, but it is only loaded for the way home.
/// </summary>
public class NightSkyView : MonoBehaviour
{
    // In seconds
    private const float NightDuration = 7.5f;
    private const float DrawDuration = 1.4f;
    private const float HoldDuration = 1;
    /// <summary>
    /// Who only looks at the empty place gets there too, but that takes longer, and it starts after the words. They may still raise
    /// their hand.
    /// </summary>
    private const float GazeDuration = 4;
    /// <summary>After this it goes on by itself.</summary>
    private const float MostPatience = 9;
    private const float GlanceDuration = 2.4f;
    private const float BetweenBeeps = .6f;
    private const float ThreadToPlayer = 2.4f;
    private const float RobotFollows = 1.3f;
    private const float BetweenWaves = 6;
    /// <summary>A hand that pointed at the empty place is still up. That is not a wave yet: the words have to say it first.</summary>
    private const float BeforeWave = 1.6f;
    /// <summary>After the words. Then the stars fall for somebody who doesn't wave too.</summary>
    private const float WavePatience = 3.5f;

    // How strong and how long a hand feels something
    private const float HoldBuzz = .12f;
    private const float LaunchBuzz = .7f;
    private const float LaunchBuzzDuration = .35f;

    /// <summary>In degrees, from the middle of the empty place to the circle around it.</summary>
    private const float RingSize = 8.5f;
    /// <summary>From the eyes to where the spark leaves when there is no hand, in metres.</summary>
    private static readonly Vector3 Heart = new(0, -.32f, .35f);

    [SerializeField]
    private NightfallView _night;

    [SerializeField, Tooltip("In the order of the journey, from left to right")]
    private SkyFriendView[] _friends;

    [SerializeField]
    private PlayerFigureView _player;

    [SerializeField]
    private RobotFigureView _robot;

    [SerializeField]
    private SkySparkView _spark;

    [SerializeField, Tooltip("Through everybody, in the same order, and then to the player")]
    private SkyThreadView _thread;

    [SerializeField, Tooltip("Around the empty place")]
    private DrawnRingView _ring;

    [SerializeField, Tooltip("Only when everybody is there")]
    private ShootingStarView _shootingStars;

    [SerializeField, Tooltip("When the player gets their place")]
    private AudioSource _wonder;

    [SerializeField, Tooltip("When the player waves and stars fall everywhere. One sound, low and high at the same time")]
    private AudioSource[] _cheers;

    [SerializeField, Tooltip("How high everybody beeps, from left to right. 1 is as high as Sputnik. Together they are one chord")]
    private float[] _notes;

    [SerializeField]
    private Color _playerInk = Color.white;

    private BotController _botController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PaintedStopView _stop;
    private PlayerRig _playerRig;
    private SkyPointer _pointer;
    private Coroutine _glance;
    private float _drawn;
    private float _nextWave;
    private bool _hidesBeams;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _pointer = new SkyPointer();
    }

    /// <param name="stop">The painted evening that this sky belongs to</param>
    public void Open(PaintedStopView stop)
    {
        _stop = stop;
        transform.SetPositionAndRotation(stop.Painting.position, stop.transform.rotation);
        _night.Begin(stop);
    }

    /// <summary>The painting hangs in front of the eyes of the player, and so does everybody in the sky.</summary>
    private void Update()
    {
        if (_stop != null)
            transform.position = _stop.Painting.position;
        if (_player.IsThere)
            WaveBack();
        if (_hidesBeams)
            ShowBeams(_menuModel.IsOpen);
    }

    /// <summary>For a player who leaves in the middle of it.</summary>
    private void OnDisable() => GiveBackBeams();

    // --- The night ---

    public IEnumerator FallNight()
    {
        for (var time = 0f; time < NightDuration; time += Time.deltaTime)
        {
            _night.Show(Mathf.SmoothStep(0, 1, time / NightDuration));
            yield return null;
        }

        _night.Show(1);
    }

    // --- Everybody ---

    public SkyFriendView FriendWith(string line) => _friends.First(friend => friend.Line == line);

    /// <summary>A spark takes the eyes of the player along, and there somebody unfolds. It goes on when the player sees who that is.</summary>
    /// <param name="from">Where the spark leaves, in the world</param>
    /// <param name="listener">Who came down to hear the answers, and looks up at everybody</param>
    public IEnumerator Launch(SkyFriendView friend, Vector3 from, SpacecraftView listener)
    {
        yield return new WaitWhile(() => _menuModel.IsOpen);
        LookUp(friend.transform);
        listener.LookAt(friend.transform.position);
        yield return _spark.Fly(from, friend.FirstStar, friend.Ink);
        foreach (var other in _friends.Where(other => other.IsThere))
            other.LookAt(friend.transform.position);
        yield return friend.Unfold();
        _night.Starlight = Count / (_friends.Length + 1f);
    }

    public void Listen(SpacecraftView listener)
    {
        listener.LookAt(null);
        foreach (var friend in _friends.Where(friend => friend.IsThere))
            friend.LookAt(null);
    }

    private int Count => _friends.Count(friend => friend.IsThere);

    /// <summary>The robot looks up for a moment, and then at the player again.</summary>
    private void LookUp(Transform sight)
    {
        if (_glance != null)
            StopCoroutine(_glance);
        _glance = StartCoroutine(Glance(sight));
    }

    private IEnumerator Glance(Transform sight)
    {
        _botController.LookAt(sight);
        yield return new WaitForSeconds(GlanceDuration);
        _botController.LookAt(null);
    }

    /// <summary>
    /// They all answer Sputnik in its own language, one after the other. Together that is a chord. With every beep the thread gets to the
    /// next one.
    /// </summary>
    public IEnumerator BeepTogether()
    {
        yield return new WaitWhile(() => _menuModel.IsOpen);
        for (var i = 0; i < _friends.Length; i++)
        {
            _friends[i].Beep(_notes[i]);
            if (i < _friends.Length - 1)
                _thread.RunTo(i + 1, BetweenBeeps);
            yield return new WaitForSeconds(BetweenBeeps);
        }

        yield return new WaitForSeconds(GlanceDuration);
        foreach (var friend in _friends)
            friend.Rest();
    }

    // --- The player ---

    /// <summary>The beam of a hand in the air would be a line right through the stars. In the menu the player needs their beams.</summary>
    private void ShowBeams(bool areNeeded)
    {
        if (_playerRig.HasBeams != areNeeded)
            _playerRig.ShowBeams(areNeeded);
    }

    /// <summary>The story is over, so the player can point at things again.</summary>
    public void GiveBackBeams()
    {
        _hidesBeams = false;
        ShowBeams(true);
    }

    /// <summary>The circle around the place that is still empty.</summary>
    public void ShowEmptyPlace()
    {
        _drawn = 0;
        _player.PutOnSuit();
        foreach (var friend in _friends)
            friend.LookAt(_player.transform.position);
        LookUp(_player.transform);
    }

    /// <summary>The player points at the empty place and holds still. Then a spark leaves from their own hand, and there they are.</summary>
    public IEnumerator WelcomePlayer(SpacecraftView listener)
    {
        yield return WaitForPlayer();
        _ring.Hide();
        if (_pointer.Hand != null)
            _pointer.Hand.Vibrate(LaunchBuzz, LaunchBuzzDuration);

        _hidesBeams = true;
        LookUp(_player.transform);
        listener.LookAt(_player.transform.position);
        yield return _spark.Fly(PlaceOfHand(), _player.FirstStar, _playerInk);
        _wonder.Play();
        _player.Brighten(1);
        _thread.RunToEnd(ThreadToPlayer);
        _night.Starlight = 1;
        StartCoroutine(_robot.Unfold(RobotFollows));
        yield return _player.Unfold();
        _shootingStars.enabled = true;
        Listen(listener);
        GreetPlayer();
    }

    private IEnumerator WaitForPlayer()
    {
        var (held, quiet) = (0f, 0f);
        while (held < 1 && quiet < MostPatience)
        {
            yield return null;
            if (_menuModel.IsOpen)
                continue;

            var sight = _player.transform.position;
            var toPlace = (sight - _playerRig.Camera.transform.position).normalized;
            _pointer.Aim(toPlace, RingSize);
            var isPointing = _pointer.Direction is { } direction && Vector3.Angle(direction, toPlace) < RingSize;
            var hasHand = _pointer.Hand != null;
            var isHeld = isPointing && (hasHand || !_minigameController.IsTalking);
            held = Mathf.MoveTowards(held, isHeld ? 1 : 0, Time.deltaTime / (hasHand ? HoldDuration : GazeDuration));
            if (!isPointing && !_minigameController.IsTalking)
                quiet += Time.deltaTime;

            _drawn = Mathf.MoveTowards(_drawn, 1, Time.deltaTime / DrawDuration);
            _ring.Show(sight, RingSize, 1, _drawn, held);
            if (isPointing && hasHand)
                _pointer.Hand.Vibrate(HoldBuzz * held, Time.deltaTime);
        }
    }

    /// <summary>
    /// The player waves, everybody waves back, and stars fall everywhere. Somebody who can't wave, or doesn't want to, sees all of that
    /// too, a little later.
    /// </summary>
    public IEnumerator Celebrate()
    {
        yield return new WaitForSeconds(BeforeWave);
        var quiet = 0f;
        while (_menuModel.IsOpen || (!_player.IsWaving && quiet < WavePatience))
        {
            yield return null;
            if (!_menuModel.IsOpen && !_minigameController.IsTalking)
                quiet += Time.deltaTime;
        }

        _shootingStars.Shower();
        foreach (var cheer in _cheers)
            cheer.Play();
        GreetPlayer();
    }

    private Vector3 PlaceOfHand()
    {
        if (_pointer.Hand != null)
            return _pointer.Hand.HandOrigin().position;

        var eyes = _playerRig.Camera.transform.position;
        return eyes + Quaternion.LookRotation(_playerRig.FlatForward) * Heart;
    }

    /// <summary>When the player has a hand in the air, their astronaut has that too, and everybody waves back.</summary>
    private void WaveBack()
    {
        if (Time.time > _nextWave && _player.IsWaving)
            GreetPlayer();
    }

    private void GreetPlayer()
    {
        _nextWave = Time.time + BetweenWaves;
        foreach (var friend in _friends)
            friend.Greet();
    }
}
