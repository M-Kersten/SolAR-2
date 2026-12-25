using UnityEngine;

/// <summary>What the player hears around the moments in which the view is black, and when there is a new stamp.</summary>
[RequireComponent(typeof(AudioSource))]
public class TravelSoundView : MonoBehaviour
{
    [SerializeField, Tooltip("At the start of every journey, also of a short one to a landmark")]
    private AudioClip _leave;

    [SerializeField, Tooltip("The player comes down on a planet")]
    private AudioClip _land;

    [SerializeField, Tooltip("The planets appear around the player")]
    private AudioClip _openSpace;

    [SerializeField, Tooltip("The tune of the travel agency, together with the stamp")]
    private AudioClip _newStamp;

    private AudioSource _audioSource;
    private FaderModel _faderModel;
    private PassportModel _passportModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _faderModel = App.Get<FaderModel>();
        _passportModel = App.Get<PassportModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _faderModel.OnFadeStart += Leave;
        _passportModel.OnStamped += Celebrate;
        _playerStateModel.OnStateChanged += Arrive;
    }

    private void OnDestroy()
    {
        _faderModel.OnFadeStart -= Leave;
        _passportModel.OnStamped -= Celebrate;
        _playerStateModel.OnStateChanged -= Arrive;
    }

    private void Leave() => _audioSource.PlayOneShot(_leave);

    private void Celebrate() => _audioSource.PlayOneShot(_newStamp);

    private void Arrive(PlayerState state)
    {
        if (state == PlayerState.Surface)
            _audioSource.PlayOneShot(_land);
        else if (state == PlayerState.Space)
            _audioSource.PlayOneShot(_openSpace);
    }
}
