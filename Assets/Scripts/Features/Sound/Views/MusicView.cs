using UnityEngine;

/// <summary>
/// The music of the place where the player is: the travel agency, space or a planet. It is softer while somebody talks, and
/// as soft as a game asks for.
/// </summary>
public class MusicView : MonoBehaviour
{
    private const float FadeDuration = 1.8f;
    private const float TalkVolume = .4f;
    /// <summary>Per second. Quickly out of the way of a voice, and slowly back.</summary>
    private const float SofterSpeed = 2.5f;
    private const float LouderSpeed = .5f;
    /// <summary>The same while the planets are born, because the best moments come right after a line.</summary>
    private const float BirthLouderSpeed = 1.6f;
    // The music for the birth of the planets, in seconds: that is when the last chord begins, and so long it sounds before the
    // music of space comes in
    private const float BirthChord = 24;
    private const float BirthChordDuration = 2.5f;

    [SerializeField, Tooltip("A loop, for the travel agency")]
    private AudioClip _kiosk;

    [SerializeField, Tooltip("A loop, for when the solar system is in the room")]
    private AudioClip _space;

    [SerializeField, Tooltip("Once, while the planets are born")]
    private AudioClip _birth;

    [SerializeField, Tooltip("Two of them, so that one can fade out while the other fades in")]
    private AudioSource[] _players;

    [SerializeField, Range(0, 1)]
    private float _volume = .4f;

    [SerializeField, Range(0, 1), Tooltip("While the planets are born, because then it isn't in the background")]
    private float _birthVolume = .85f;

    [SerializeField, Range(0, 1), Tooltip("What a voice leaves of the music while the planets are born")]
    private float _birthTalkVolume = .6f;

    private DialogModel _dialogModel;
    private MinigameModel _minigameModel;
    private PlacementModel _placementModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private float[] _fades;
    private int _current;
    private float _silentFrom;
    /// <summary>From 0 to 1: what a voice or a game leaves of the music.</summary>
    private float _room = 1;
    /// <summary>For the music of space, when the planets have just been born.</summary>
    private float _waitUntil;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _minigameModel = App.Get<MinigameModel>();
        _placementModel = App.Get<PlacementModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _fades = new float[_players.Length];

        _dialogModel.OnTalk += ListenTo;
        _minigameModel.OnMusicChanged += FollowGame;
        _placementModel.OnBirth += AccompanyBirth;
        _playerStateModel.OnStateChanged += Follow;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= ListenTo;
        _minigameModel.OnMusicChanged -= FollowGame;
        _placementModel.OnBirth -= AccompanyBirth;
        _playerStateModel.OnStateChanged -= Follow;
    }

    /// <summary>
    /// It ends together with the birth. The first time all of it is heard, and it begins right away because it has been made for
    /// that. After that only the end.
    /// </summary>
    private void AccompanyBirth(BirthTimes times)
    {
        Play(_birth);
        _players[_current].time = Mathf.Max(0, BirthChord - times.Duration);
        _fades[_current] = 1;
    }

    private void Follow(PlayerState state)
    {
        _waitUntil = state == PlayerState.Space && IsBirth(_current) ? Time.time + BirthChordDuration : 0;
        if (_waitUntil > 0)
            return;

        Play(state switch
        {
            PlayerState.Intro => _kiosk,
            PlayerState.Surface => _planetModel.CurrentPlanetInfo.Music,
            _ => _space
        });
    }

    private void FollowGame() => Play(_minigameModel.Music);

    private void Play(AudioClip music)
    {
        if (_players[_current].clip == music)
            return;

        _current = 1 - _current;
        _fades[_current] = 0;
        _players[_current].clip = music;
        _players[_current].loop = music != _birth;
        if (music != null)
            _players[_current].Play();
    }

    /// <summary>A line that has not been recorded is only text, and the music can go on.</summary>
    private void ListenTo(DialogItem dialog)
    {
        if (dialog.Voice != null)
            _silentFrom = Time.time + dialog.Voice.length;
    }

    private void Update()
    {
        if (_waitUntil > 0 && Time.time >= _waitUntil)
        {
            _waitUntil = 0;
            Play(_space);
        }

        MakeRoom();

        for (var i = 0; i < _players.Length; i++)
        {
            _fades[i] = Mathf.MoveTowards(_fades[i], i == _current ? 1 : 0, Time.deltaTime / FadeDuration);
            _players[i].volume = (IsBirth(i) ? _birthVolume : _volume) * _room * Mathf.Sqrt(_fades[i]);
            if (_fades[i] <= 0 && i != _current && _players[i].clip != null)
                Clear(_players[i]);
        }
    }

    private void MakeRoom()
    {
        var isBirth = IsBirth(_current);
        var talkVolume = isBirth ? _birthTalkVolume : TalkVolume;
        var louderSpeed = isBirth ? BirthLouderSpeed : LouderSpeed;
        var goal = _minigameModel.IsMusicHushed ? 0 : Mathf.Min(_minigameModel.MusicVolume, Time.time < _silentFrom ? talkVolume : 1);
        _room = Mathf.MoveTowards(_room, goal, Time.deltaTime * (goal < _room ? SofterSpeed : louderSpeed));
    }

    private bool IsBirth(int player) => _players[player].clip == _birth;

    /// <summary>Music is read from the disk while it plays, also when nobody hears it.</summary>
    private static void Clear(AudioSource player)
    {
        player.Stop();
        player.clip = null;
    }
}
