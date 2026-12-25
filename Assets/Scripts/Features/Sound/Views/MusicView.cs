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

    [SerializeField, Tooltip("A loop, for the travel agency")]
    private AudioClip _kiosk;

    [SerializeField, Tooltip("A loop, for when the solar system is in the room")]
    private AudioClip _space;

    [SerializeField, Tooltip("Two of them, so that one can fade out while the other fades in")]
    private AudioSource[] _players;

    [SerializeField, Range(0, 1)]
    private float _volume = .4f;

    private DialogModel _dialogModel;
    private MinigameModel _minigameModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private float[] _fades;
    private int _current;
    private float _silentFrom;
    /// <summary>From 0 to 1: what a voice or a game leaves of the music.</summary>
    private float _room = 1;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _minigameModel = App.Get<MinigameModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _fades = new float[_players.Length];

        _dialogModel.OnTalk += ListenTo;
        _playerStateModel.OnStateChanged += Follow;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= ListenTo;
        _playerStateModel.OnStateChanged -= Follow;
    }

    private void Follow(PlayerState state)
    {
        Play(state switch
        {
            PlayerState.Intro => _kiosk,
            PlayerState.Surface => _planetModel.CurrentPlanetInfo.Music,
            _ => _space
        });
    }

    private void Play(AudioClip music)
    {
        if (_players[_current].clip == music)
            return;

        _current = 1 - _current;
        _fades[_current] = 0;
        _players[_current].clip = music;
        if (music != null)
            _players[_current].Play();
    }

    /// <summary>A line that has not been recorded is only text, and the music can go on.</summary>
    private void ListenTo(DialogItem dialog)
    {
        if (dialog.Sound != null)
            _silentFrom = Time.time + dialog.Sound.length;
    }

    private void Update()
    {
        var game = _minigameModel.Current;
        var goal = Mathf.Min(game != null ? game.MusicVolume : 1, Time.time < _silentFrom ? TalkVolume : 1);
        _room = Mathf.MoveTowards(_room, goal, Time.deltaTime * (goal < _room ? SofterSpeed : LouderSpeed));

        for (var i = 0; i < _players.Length; i++)
        {
            _fades[i] = Mathf.MoveTowards(_fades[i], i == _current ? 1 : 0, Time.deltaTime / FadeDuration);
            _players[i].volume = _volume * _room * Mathf.Sqrt(_fades[i]);
            if (_fades[i] <= 0 && i != _current && _players[i].clip != null)
                Clear(_players[i]);
        }
    }

    /// <summary>Music is read from the disk while it plays, also when nobody hears it.</summary>
    private static void Clear(AudioSource player)
    {
        player.Stop();
        player.clip = null;
    }
}
