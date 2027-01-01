using System.Collections;
using UnityEngine;

/// <summary>
/// A thunderstorm in the clouds, far away from the deck. It can begin at the worst moment: right after the robot has said how brave it is. Later it only
/// flashes now and then, and not while somebody says something or during a game.
/// </summary>
public class FarStormView : MonoBehaviour
{
    // In seconds in which it is quiet
    private const float ShortestPause = 6;
    private const float LongestPause = 14;
    /// <summary>When the robot doesn't say it, because they were here before.</summary>
    private const float LongestWaitForBoast = 12;
    /// <summary>A recording is silent for another .4 seconds at the end, so this is half a second after the last word.</summary>
    private const float StrikesAfterBoast = .1f;
    /// <summary>After the first one is over. Who looks behind them then, sees the next one.</summary>
    private const float StrikesAgainAfter = .6f;
    private const float LooksBackFor = 1.4f;
    /// <summary>In metres per second.</summary>
    private const float Fright = 1.3f;

    [SerializeField]
    private CloudFlashView _flash;

    [SerializeField, Tooltip("What the robot says when it thinks that it isn't afraid. Can be empty")]
    private DialogItem _boast;

    [SerializeField, Tooltip("The first one gives the robot a fright, and the second one follows soon")]
    private CloudStrike[] _strikes;

    private BotController _botController;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private MinigameModel _minigameModel;
    private bool _hasBoasted;
    private bool _looksBack;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _minigameModel = App.Get<MinigameModel>();
        _dialogModel.OnTalk += Listen;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= Listen;
        LookAhead();
    }

    private bool IsQuiet => !_dialogController.IsTalking && !_landmarkModel.IsSailing && !_menuModel.IsOpen && _minigameModel.Current == null;

    private void Listen(DialogItem dialog) => _hasBoasted |= dialog == _boast;

    private IEnumerator Start()
    {
        var last = 0;
        if (_boast != null)
            yield return FrightenRobot();
        while (true)
        {
            var pause = Random.Range(ShortestPause, LongestPause);
            for (var quiet = 0f; quiet < pause; quiet += IsQuiet ? Time.deltaTime : 0)
                yield return null;

            // Never twice in the same cloud
            last = (last + Random.Range(1, _strikes.Length)) % _strikes.Length;
            _flash.Strike(_strikes[last]);
        }
    }

    private IEnumerator FrightenRobot()
    {
        for (var quiet = 0f; !_hasBoasted && quiet < LongestWaitForBoast; quiet += IsQuiet ? Time.deltaTime : 0)
            yield return null;
        if (!_hasBoasted)
            yield break;

        yield return new WaitForSeconds((_boast.Voice != null ? _boast.VoiceDuration : _boast.Duration) + StrikesAfterBoast);
        _flash.Strike(_strikes[0]);
        _minigameController.HushMusic(this, true);
        yield return new WaitForSeconds(_strikes[0].ThunderDelay);
        _botController.Bump(Fright);
        _botController.LookAt(_flash.Thunder);
        _looksBack = true;
        yield return new WaitWhile(() => _flash.IsStriking);
        yield return new WaitForSeconds(StrikesAgainAfter);
        _flash.Strike(_strikes[1]);
        yield return new WaitForSeconds(LooksBackFor);
        LookAhead();
    }

    private void LookAhead()
    {
        _minigameController.HushMusic(this, false);
        if (_looksBack)
            _botController.LookAt(null);
        _looksBack = false;
    }
}
