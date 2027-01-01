using System.Collections;
using UnityEngine;

/// <summary>
/// The one that the player meets on a planet. It is somewhere on its own, and busy until the player comes and looks at it. Then
/// it says hello, and does something else every time that the player points at it. During a game it does what that game tells.
/// From another place the player sees it in the distance. There it only greets when the robot asks if they want to go to it.
/// The stories in its text file: Alone, Welcome, Stay, Meet, and as many as you like with the name Act.
/// </summary>
public class SpacecraftView : CharacterView
{
    // The screen is still black
    private const float TimeToLand = 1.2f;
    private const float SeenAngle = 27;
    private const float SeenTime = .6f;
    // Who is shy waits until the player is this much further away
    private const float SafeMargin = .2f;
    // With more clouds around the deck than this, the player would miss how it says hello
    private const float ThinClouds = .1f;
    /// <summary>After this many seconds it is glad that the player looks at it again.</summary>
    private const float LongAgo = 7;

    [SerializeField, Tooltip("It hides when the player comes closer than this, in metres. 0 when it is not shy. Needs the story Hide")]
    private float _shyDistance;

    [SerializeField, Tooltip("The player sees it from another place, and has to travel to meet it")]
    private bool _isFarAway;

    private LandmarkModel _landmarkModel;
    private LandmarkView _landmark;
    /// <summary>Where the lookout deck has to sail to. Null on a planet where that is not so.</summary>
    private PaintedStopView _stop;
    private int _nextAct;
    private int _nextStay;
    /// <summary>How long the player has not looked at it, in seconds.</summary>
    private float _unseen;
    private bool _hasStarted;
    private bool _isMeeting;
    private bool _isHiding;
    private bool _isInGame;

    protected override void Awake()
    {
        base.Awake();
        _landmarkModel = App.Get<LandmarkModel>();
        _landmark = GetComponentInParent<LandmarkView>();
        _stop = GetComponentInParent<PaintedStopView>();
        _landmarkModel.OnMet += Meet;
    }

    private void Start()
    {
        Begin(Script.StoriesOf("Alone")[0][0].Mood);
        Tell(_isFarAway ? WaitFarAway() : WaitForPlayer());
        _hasStarted = true;
    }

    /// <summary>The player was at another place, and that stopped its story.</summary>
    private void OnEnable()
    {
        _isMeeting = false;
        _isHiding = false;
        if (_hasStarted && !_isInGame)
            Tell(_isFarAway ? WaitFarAway() : Stay());
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnMet -= Meet;
    }

    protected override void Update()
    {
        base.Update();
        if (!_isHiding && !_isInGame && IsCloserThan(_shyDistance))
            Tell(Hide());
        if (!_isFarAway)
            WatchPlayer();
    }

    /// <summary>In the corner of their eye the player already sees that it is glad.</summary>
    private void WatchPlayer()
    {
        if (!IsSeen())
        {
            _unseen += Time.deltaTime;
            return;
        }

        if (_unseen > LongAgo)
            Notice();
        _unseen = 0;
    }

    public override void Feel(string mood)
    {
        _isInGame = true;
        _isMeeting = false;
        base.Feel(mood);
    }

    /// <summary>The game is over, so it does what it likes again. Out of sight it waits with that until the player comes back.</summary>
    public void Relax()
    {
        _isInGame = false;
        if (isActiveAndEnabled)
            Tell(Stay());
    }

    private void Meet(LandmarkView landmark)
    {
        if (landmark == _landmark && !_isMeeting && !_isHiding && !_isInGame)
            Tell(Perform());
    }

    private IEnumerator WaitForPlayer()
    {
        var alone = Script.StoriesOf("Alone")[0];
        var seen = -TimeToLand;
        for (var beat = 0; ; beat = (beat + 1) % alone.Length)
        {
            Show(alone[beat].Mood);
            for (var left = alone[beat].Duration(); left > 0; left -= Time.deltaTime)
            {
                seen = seen < 0 || IsSeen() ? seen + Time.deltaTime : 0;
                if (seen > SeenTime)
                {
                    Tell(Welcome());
                    yield break;
                }

                yield return null;
            }
        }
    }

    /// <summary>It goes on with what it does, until the robot asks the player to visit it.</summary>
    private IEnumerator WaitFarAway()
    {
        var alone = Script.StoriesOf("Alone")[0];
        for (var beat = 0; ; beat = (beat + 1) % alone.Length)
        {
            Show(alone[beat].Mood);
            for (var left = alone[beat].Duration(); left > 0; left -= Time.deltaTime)
            {
                if (_landmarkModel.Invited == _landmark)
                {
                    yield return Play(Script.StoriesOf("Welcome")[0]);
                    yield return new WaitWhile(() => _landmarkModel.Invited == _landmark);
                    break;
                }

                yield return null;
            }
        }
    }

    private IEnumerator Welcome()
    {
        yield return Play(Script.StoriesOf("Welcome")[0]);
        Tell(Stay());
    }

    private IEnumerator Stay()
    {
        while (true)
        {
            var stays = Script.StoriesOf("Stay");
            yield return Play(stays[_nextStay++ % stays.Count]);
            yield return Play(NextAct());
        }
    }

    private IEnumerator Perform()
    {
        _isMeeting = true;
        yield return Play(Script.StoriesOf("Meet")[0]);
        yield return Play(NextAct());
        _isMeeting = false;
        Tell(Stay());
    }

    private IEnumerator Hide()
    {
        _isHiding = true;
        _isMeeting = false;
        var hide = Script.StoriesOf("Hide")[0];
        Show(hide[0].Mood);
        yield return new WaitWhile(() => IsCloserThan(_shyDistance + SafeMargin));
        yield return Play(hide);
        _isHiding = false;
        Tell(Stay());
    }

    private Beat[] NextAct()
    {
        var acts = Script.StoriesOf("Act");
        return acts[_nextAct++ % acts.Count];
    }

    private bool IsSeen()
    {
        if (_stop != null && _stop.Clouds > ThinClouds)
            return false;

        var player = Player.Camera.transform;
        return Vector3.Angle(player.forward, EyePosition - player.position) < SeenAngle;
    }

    private bool IsCloserThan(float distance) => Vector3.Distance(Player.Camera.transform.position, EyePosition) < distance;
}
