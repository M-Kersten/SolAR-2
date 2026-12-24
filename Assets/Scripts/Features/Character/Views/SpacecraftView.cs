using System.Collections;
using UnityEngine;

/// <summary>
/// The one that the player meets on a planet, right next to where they stand. It is busy until the player looks at it. Then
/// it says hello, and does something else every time that the player points at it.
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

    [SerializeField, Tooltip("It hides when the player comes closer than this, in metres. 0 when it is not shy. Needs the story Hide")]
    private float _shyDistance;

    private LandmarkModel _landmarkModel;
    private LandmarkView _landmark;
    private int _nextAct;
    private bool _isMeeting;
    private bool _isHiding;

    protected override void Awake()
    {
        base.Awake();
        _landmarkModel = App.Get<LandmarkModel>();
        _landmark = GetComponentInParent<LandmarkView>();
        _landmarkModel.OnMet += Meet;
    }

    private void Start()
    {
        Begin(Script.StoriesOf("Alone")[0][0].Mood);
        Tell(WaitForPlayer());
    }

    private void OnDestroy()
    {
        _landmarkModel.OnMet -= Meet;
    }

    protected override void Update()
    {
        base.Update();
        if (!_isHiding && IsCloserThan(_shyDistance))
            Tell(Hide());
    }

    private void Meet(LandmarkView landmark)
    {
        if (landmark == _landmark && !_isMeeting && !_isHiding)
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

    private IEnumerator Welcome()
    {
        yield return Play(Script.StoriesOf("Welcome")[0]);
        Tell(Stay());
    }

    private IEnumerator Stay()
    {
        while (true)
        {
            yield return Play(Script.StoriesOf("Stay")[0]);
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
        var player = Player.Camera.transform;
        return Vector3.Angle(player.forward, EyePosition - player.position) < SeenAngle;
    }

    private bool IsCloserThan(float distance) => Vector3.Distance(Player.Camera.transform.position, EyePosition) < distance;
}
