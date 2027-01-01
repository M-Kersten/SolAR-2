using UnityEngine;

/// <summary>
/// The sound of the launch. Sound is slow, so the player hears what the rocket did a moment ago, from where it was then: high in
/// the sky that is more than two seconds. The further it is, the deeper it sounds, because it flies away.
/// </summary>
public class RocketSoundView : MonoBehaviour
{
    private const float SpeedOfSound = 343;
    private const float LaunchDistance = 36;
    /// <summary>In metres. The sound hangs this close to the player, in the right direction.</summary>
    private const float NearPlayer = 9;

    // The deep part of the sound comes much further than the crackling
    private const float RumbleFallOff = .55f;
    private const float RoarFallOff = 1.05f;
    private const float LoudestRumble = .85f;
    private const float LoudestRoar = .66f;
    private const float LowestPitch = .62f;

    // What hangs loose on the deck starts to rattle above the first loudness, and rattles at its worst at the second
    private const float RattlesFrom = .15f;
    private const float RattlesMost = .9f;
    private const float LoudestRattle = .55f;

    // Everybody has to be able to hear what the robot says, so the fire steps back for that
    private const float WhileTalking = .5f;
    private const float RumbleWhileTalking = .75f;
    private const float StepBackDuration = .4f;

    // For the controllers, which buzz along
    private const float Shaking = .9f;
    private const float ShakingStep = .1f;

    [SerializeField]
    private RocketView _rocket;

    [SerializeField, Tooltip("A loop, deep")]
    private AudioSource _rumble;

    [SerializeField, Tooltip("A loop, that crackles")]
    private AudioSource _roar;

    [SerializeField]
    private AudioSource _ignition;

    [SerializeField, Tooltip("A loop. Stays on the deck, close to the player")]
    private AudioSource _rattle;

    [SerializeField, Tooltip("When the four at its sides fall off")]
    private AudioSource _split;

    [SerializeField, Tooltip("It rolls on over the steppe when the rocket is gone")]
    private AudioSource _echo;

    private PlayerRig _playerRig;
    private MinigameController _minigameController;
    private float _steppedBack;
    private float _nextShake;
    private bool _hasBegun;
    private bool _hasSplit;
    private bool _hasEnded;

    /// <summary>From 0 to 1: how loud it is for the player now.</summary>
    public float Loudness { get; private set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _minigameController = App.Get<MinigameController>();
    }

    private void Update()
    {
        if (_hasEnded || _rocket.Time < -100)
            return;

        if (!_hasBegun)
            Begin();

        var eyes = _playerRig.Camera.transform.position;
        var then = TimeOfSound(eyes);
        var place = _rocket.TailAt(then);
        var toRocket = place - eyes;
        var distance = toRocket.magnitude;
        var fire = _rocket.FireAt(then);
        var away = Mathf.Max(1, distance / LaunchDistance);
        transform.position = eyes + toRocket / distance * NearPlayer;

        Loudness = fire * Mathf.Pow(away, -RoarFallOff);
        _steppedBack = Mathf.MoveTowards(_steppedBack, _minigameController.IsTalking ? 1 : 0, Time.deltaTime / StepBackDuration);
        var rumbleRoom = Mathf.Lerp(1, RumbleWhileTalking, _steppedBack);
        _rumble.volume = LoudestRumble * Mathf.Sqrt(fire) * Mathf.Pow(away, -RumbleFallOff) * rumbleRoom;
        var room = Mathf.Lerp(1, WhileTalking, _steppedBack);
        _roar.volume = LoudestRoar * Loudness * room;
        _rattle.volume = LoudestRattle * Mathf.InverseLerp(RattlesFrom, RattlesMost, Loudness) * room;
        var speed = (_rocket.TailAt(then + .1f) - place).magnitude / .1f;
        _rumble.pitch = _roar.pitch = Mathf.Max(LowestPitch, 1 / (1 + speed / SpeedOfSound));
        Shake();
        if (!_hasSplit && !_rocket.HasSidesAt(then))
            Split();
        if (fire <= 0 && then > 0)
            End();
    }

    /// <summary>When the sound that the player hears now left the rocket. The rocket moved on since then.</summary>
    private float TimeOfSound(Vector3 eyes)
    {
        var then = _rocket.Time;
        for (var i = 0; i < 4; i++)
            then = _rocket.Time - Vector3.Distance(_rocket.TailAt(then), eyes) / SpeedOfSound;
        return then;
    }

    private void Begin()
    {
        _hasBegun = true;
        _ignition.Play();
        _rumble.volume = _roar.volume = _rattle.volume = 0;
        _rumble.Play();
        _roar.Play();
        _rattle.Play();
    }

    private void Split()
    {
        _hasSplit = true;
        _split.Play();
    }

    private void End()
    {
        _hasEnded = true;
        Loudness = 0;
        _rumble.Stop();
        _roar.Stop();
        _rattle.Stop();
        _echo.Play();
    }

    private void Shake()
    {
        if (Time.time < _nextShake || Loudness < .04f)
            return;

        _nextShake = Time.time + ShakingStep;
        _playerRig.Vibrate(Shaking * Loudness, ShakingStep);
    }
}
