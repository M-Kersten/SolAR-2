using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// The way to the dark storm goes through a thunderstorm. The lookout deck stays still, but the clouds get dark, and there is lightning on all sides. The
/// first time that takes longer, and the robot wants to stay close to the player.
/// </summary>
public class StormRideView : MonoBehaviour
{
    // In metres per second
    private const float Fright = 1.2f;
    private const float LargestFright = 1.7f;
    // In seconds
    private const float RumbleFade = 1.6f;
    private const float EyesClosedFor = 1.3f;

    [SerializeField, Tooltip("Who sails there goes through the storm")]
    private LandmarkInfo _destination;

    [SerializeField, Tooltip("Deeper into it: then it only flashes a few times, like when the player was there before")]
    private LandmarkInfo _deeper;

    [SerializeField, Tooltip("What the robot says on the way, while it holds out its hand")]
    private DialogItem _line;

    [SerializeField]
    private CloudFlashView _flash;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _rumble;

    [Header("The clouds in the storm")]
    [SerializeField]
    private Color _lightClouds = Color.grey;

    [SerializeField]
    private Color _darkClouds = Color.black;

    [Header("Strikes")]
    [SerializeField, Tooltip("As the player sees it when they look where the deck sails to")]
    private Strike[] _strikes;

    [SerializeField, Tooltip("When the robot says its line, in seconds since the deck set sail")]
    private float _lineAt = 5.9f;

    [SerializeField, Tooltip("When it is over, in seconds since the deck set sail")]
    private float _endsAt = 12;

    [SerializeField, Tooltip("The same, when it only flashes a few times")]
    private float _shortEndsAt = 5.6f;

    private BotController _botController;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private PassportModel _passportModel;
    private float _loudest;
    private float _turn;

    /// <summary>The deck has to stay in the clouds.</summary>
    public bool IsRaging { get; private set; }

    public Color LightClouds => _lightClouds;
    public Color DarkClouds => _darkClouds;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _passportModel = App.Get<PassportModel>();
        _loudest = _rumble.volume;
        _landmarkModel.OnSetSail += Begin;
    }

    private void OnDestroy()
    {
        _landmarkModel.OnSetSail -= Begin;
        _minigameController.HushMusic(this, false);
    }

    private void Begin(LandmarkView destination)
    {
        if (destination.Info != _destination && destination.Info != _deeper)
            return;

        _landmarkController.Drift();
        var ahead = transform.InverseTransformDirection(_playerRig.FlatDirectionTo(destination.Middle));
        _turn = Mathf.Atan2(ahead.x, ahead.z) * Mathf.Rad2Deg;
        StartCoroutine(Rage(destination.Info == _destination && !_passportModel.HasSeen(_destination)));
    }

    private IEnumerator Rage(bool isFirstTime)
    {
        IsRaging = true;
        var endsAt = isFirstTime ? _endsAt : _shortEndsAt;
        StartCoroutine(Rumble(endsAt));
        if (isFirstTime)
            StartCoroutine(StayClose());
        _minigameController.HushMusic(this, isFirstTime);

        var time = 0f;
        foreach (var strike in _strikes)
        {
            if (strike.At > endsAt)
                break;

            for (; time < strike.At; time += Time.deltaTime)
                yield return null;
            _flash.Strike(strike.Flash, _turn);
            if (isFirstTime && strike.IsClose)
                StartCoroutine(Frighten(strike));
        }

        for (; time < endsAt; time += Time.deltaTime)
            yield return null;
        IsRaging = false;
        _minigameController.HushMusic(this, false);
    }

    /// <summary>It is afraid, but it would never say that.</summary>
    private IEnumerator StayClose()
    {
        yield return new WaitForSeconds(_lineAt);
        _botController.AskForHand(_line, true);
        yield return new WaitUntil(() => !IsRaging);
        _botController.LetGoOfHand();
    }

    private IEnumerator Frighten(Strike strike)
    {
        yield return new WaitForSeconds(strike.Flash.ThunderDelay);
        var isHoldingOut = strike.At > _lineAt;
        _playerRig.Vibrate(isHoldingOut ? .5f : .25f, .3f);
        _botController.Bump(isHoldingOut ? LargestFright : Fright);
        if (!isHoldingOut)
        {
            _botController.Move(BotAnimation.Do_Shock_And_Awe);
            yield break;
        }

        _botController.CloseEyes(true);
        yield return new WaitForSeconds(EyesClosedFor);
        _botController.CloseEyes(false);
    }

    private IEnumerator Rumble(float endsAt)
    {
        _rumble.volume = 0;
        _rumble.Play();
        for (var time = 0f; time < endsAt + RumbleFade; time += Time.deltaTime)
        {
            _rumble.volume = _loudest * Mathf.SmoothStep(0, 1, Mathf.Min(time, endsAt + RumbleFade - time) / RumbleFade);
            yield return null;
        }

        _rumble.Stop();
    }

    [Serializable]
    private struct Strike
    {
        [Tooltip("In seconds since the deck set sail")]
        public float At;
        [Tooltip("The robot gets a fright, and the player feels it")]
        public bool IsClose;
        public CloudStrike Flash;
    }
}
