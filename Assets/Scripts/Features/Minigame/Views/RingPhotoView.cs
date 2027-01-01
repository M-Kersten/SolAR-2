using System.Collections;
using UnityEngine;

/// <summary>
/// The second photo of Voyager 2, from behind Uranus. Only there the sun shines through the dust between the rings, and the
/// real photo of that took 96 seconds. The deck sails into the shadow of the planet, and the player follows a small moon once
/// around it: where that has been, the rings are full of light. When nobody follows it, it goes round on its own. After that
/// the robot has a poster of this planet at last, and the deck sails back to the light.
/// </summary>
public class RingPhotoView : StoryGameView
{
    // Name of the line in the settings of the game
    private const string PosterLine = "Poster";

    // Moods of Voyager
    private const string InPhoto = "Photo";
    private const string Proud = "Happy";

    // In seconds
    private const float RoundDuration = 17;
    private const float LongestWait = 4.5f;
    private const float SpeedUpDuration = 1.1f;
    private const float CloseDuration = 1.6f;
    private const float FrontFade = .7f;
    private const float OuterDuration = 4.5f;
    private const float QuietDuration = 2.5f;
    private const float PosterDuration = 5.5f;
    private const float FadeDuration = .6f;

    // In degrees
    /// <summary>The moon goes on when the player points this close to it.</summary>
    private const float FollowedWithin = 13;
    private const float HandReach = 19;
    private const float MoonSize = 3;
    private const float RingAroundMoon = 2.6f;

    // The moon goes along with the player: a bit faster when they are ahead of it, for every round
    private const float Eagerness = 22;
    private const float Slowest = .55f;
    private const float Fastest = 1.7f;

    /// <summary>For controllers: so many small ticks in one round.</summary>
    private const int Ticks = 36;
    private const float TickStrength = .12f;
    private const float TickDuration = .02f;

    // Of the sound of the light. It gets louder and higher on the way round
    private const float LowestPitch = .7f;
    private const float HighestPitch = 1.3f;
    private const float LeastHum = .12f;
    private const float MostHum = .5f;
    private const float HumSpeed = 2.5f;

    /// <summary>In metres. Far enough for the eye of Voyager to look the same way as that of the player.</summary>
    private const float SkyDistance = 40;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("Before the deck sails into the shadow")]
    private StoryLine[] _before;

    [SerializeField, Tooltip("In the shadow, before the small moon goes round")]
    private StoryLine[] _inShadow;

    [SerializeField, Tooltip("When the whole circle is lit")]
    private StoryLine[] _after;

    [SerializeField, Tooltip("Where the player met Voyager")]
    private PaintedStopView _brightSide;

    [SerializeField, Tooltip("Behind the planet")]
    private PaintedStopView _darkSide;

    [SerializeField]
    private RingLightView _rings;

    [SerializeField, Tooltip("The light of the small moon")]
    private SkyMoonView _moon;

    [SerializeField]
    private DrawnRingView _ring;

    [SerializeField]
    private WholeBodyView _body;

    [SerializeField, Tooltip("On the head of Voyager")]
    private Transform _eye;

    [SerializeField]
    private SouvenirPosterView _poster;

    [SerializeField, Tooltip("Where the robot stays in the shadow, beside the rings. In degrees to the right of the middle of the place")]
    private float _robotAngle = -52;

    [SerializeField, Tooltip("And where it shows the poster")]
    private float _posterAngle = -47;

    [SerializeField, Tooltip("A loop, for the light that comes into the rings")]
    private AudioSource _hum;

    [SerializeField, Tooltip("When the circle is round")]
    private AudioSource _closeSound;

    private BotController _botController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private SkyPointer _pointer;
    private SpacecraftView _guest;
    private StoryReader _story;
    private Transform _sight;
    private bool _isFollowing;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _pointer = new SkyPointer();
        _story = new StoryReader(_game, null);
        _sight = new GameObject("Sight").transform;
        _sight.SetParent(transform, false);
    }

    /// <summary>For a player who leaves in the middle of it.</summary>
    private void OnDisable()
    {
        _isFollowing = false;
        if (!_playerRig.HasBeams)
            _playerRig.ShowBeams(true);
    }

    private Vector3 Forward => transform.rotation * Vector3.forward;

    public override IEnumerator Play(SpacecraftView guest)
    {
        _guest = guest;
        var deck = GetComponentInParent<SailingDeckView>();
        yield return _story.Tell(guest, _before);

        yield return deck.GoAround(_darkSide, Forward);
        // Not in front of the rings
        _minigameController.MoveRobot(_robotAngle);
        yield return deck.ComeAround(Forward);
        yield return _story.Tell(guest, _inShadow);
        yield return GoRound();
        yield return Close();
        yield return _story.Tell(guest, _after);
        yield return ShowPoster();

        yield return deck.GoAround(_brightSide, -Forward);
        _minigameController.MoveRobot(_game.RobotAngle);
        yield return deck.ComeAround(-Forward);
    }

    // --- Once around the planet ---

    private IEnumerator GoRound()
    {
        var (round, speed, quiet, strength, ticks) = (0f, 0f, 0f, 0f, 0);
        _isFollowing = true;
        _guest.Feel(InPhoto);
        _hum.volume = 0;
        _hum.Play();
        while (round < 1)
        {
            yield return null;
            ShowBeams();
            if (_menuModel.IsOpen)
                continue;

            var direction = _rings.DirectionAt(round);
            _pointer.Aim(direction, HandReach);
            var isFollowed = _pointer.Direction is { } pointed && Vector3.Angle(pointed, direction) < FollowedWithin;
            quiet = isFollowed ? 0 : quiet + Time.deltaTime;
            var goal = isFollowed ? Mathf.Clamp(1 + Eagerness * _rings.PastMoon(_pointer.Direction.Value, round), Slowest, Fastest)
                : quiet > LongestWait ? 1
                : 0;
            speed = Mathf.MoveTowards(speed, goal, Time.deltaTime / SpeedUpDuration);
            round = Mathf.Min(1, round + speed * Time.deltaTime / RoundDuration);

            strength = Mathf.MoveTowards(strength, 1, Time.deltaTime / FadeDuration);
            Show(round, strength, isFollowed);
            if ((int)(round * Ticks) == ticks)
                continue;

            ticks++;
            if (isFollowed && _pointer.Hand != null)
                _pointer.Hand.Vibrate(TickStrength, TickDuration);
        }

        _isFollowing = false;
        ShowBeams();
    }

    private void Show(float round, float strength, bool isFollowed)
    {
        var direction = _rings.DirectionAt(round);
        _rings.Show(round, 0, 0, round, round > 0 ? 1 : 0);
        _moon.Show(direction, MoonSize, strength);
        _ring.Show(_moon.Place, RingAroundMoon, strength * (isFollowed ? .5f : 1), strength);
        _body.Face(direction);
        _guest.LookAt(_eye.position + direction * SkyDistance);
        _hum.pitch = Mathf.Lerp(LowestPitch, HighestPitch, round);
        _hum.volume = Mathf.Lerp(_hum.volume, Mathf.Lerp(LeastHum, MostHum, round), Smoothing.Step(HumSpeed));
    }

    /// <summary>The light runs around once more, and then two rings further away light up that nobody expected.</summary>
    private IEnumerator Close()
    {
        _ring.Hide();
        _closeSound.Play();
        _sight.position = _playerRig.Camera.transform.position + _rings.ToMiddle * SkyDistance;
        _botController.Marvel(_sight);
        _guest.Feel(Proud);
        _guest.LookAt(_sight.position);
        _body.Face(_rings.ToMiddle);
        for (var time = 0f; time < CloseDuration + OuterDuration; time += Time.deltaTime)
        {
            var closed = Mathf.SmoothStep(0, 1, time / CloseDuration);
            // It is back at the top when the circle is closed, and then it dies out
            var frontLight = 1 - Mathf.SmoothStep(0, 1, (time - CloseDuration * .8f) / FrontFade);
            _rings.Show(1, closed, Mathf.Clamp01((time - CloseDuration) / OuterDuration), closed, frontLight);
            _moon.Show(_rings.DirectionAt(1), MoonSize, 1 - closed);
            _hum.volume = Mathf.Lerp(_hum.volume, 0, Smoothing.Step(1));
            yield return null;
        }

        _moon.Hide();
        _hum.Stop();
        _rings.Show(1, 1, 1, 0, 0);
        yield return new WaitForSeconds(QuietDuration);
        _body.FacePlayer();
        _guest.LookAt(null);
    }

    // --- The poster ---

    private IEnumerator ShowPoster()
    {
        yield return _poster.Unroll(Quaternion.AngleAxis(_posterAngle, Vector3.up) * Forward);
        _minigameController.Tell(_game, PosterLine);
        yield return _minigameController.WaitForLine(PosterDuration);
        yield return _poster.RollUp();
    }

    /// <summary>Who follows the moon sees where they point: the light is there. In the menu they need their beams.</summary>
    private void ShowBeams()
    {
        var isNeeded = !_isFollowing || _menuModel.IsOpen;
        if (_playerRig.HasBeams != isNeeded)
            _playerRig.ShowBeams(isNeeded);
    }
}
