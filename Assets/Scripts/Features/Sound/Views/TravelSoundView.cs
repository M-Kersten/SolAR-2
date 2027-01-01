using DG.Tweening;
using UnityEngine;

/// <summary>What the player hears around the moments in which the view is black, and when there is a new stamp.</summary>
[RequireComponent(typeof(AudioSource))]
public class TravelSoundView : MonoBehaviour
{
    /// <summary>In seconds after the robot has left for a planet. Then the dust is as fast as it gets.</summary>
    private const float LeaveDelay = 1.2f;

    [SerializeField, Tooltip("At the start of every journey, also of a short one to a landmark")]
    private AudioClip _leave;

    [SerializeField, Tooltip("The player comes down on a planet")]
    private AudioClip _land;

    [SerializeField, Tooltip("The player is back from a planet, and the planets appear around them")]
    private AudioClip _openSpace;

    [SerializeField, Tooltip("The tune of the travel agency, together with the stamp")]
    private AudioClip _newStamp;

    private AudioSource _audioSource;
    private FaderModel _faderModel;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    /// <summary>What belongs to where the player is now. They hear it as soon as they see that.</summary>
    private AudioClip _arrival;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _faderModel = App.Get<FaderModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLeaving += LeaveSpace;
        _faderModel.OnFadeStart += Leave;
        _faderModel.OnReveal += Arrive;
        _passportModel.OnStamped += Celebrate;
        _playerStateModel.OnStateChanged += ChooseArrival;
    }

    private void OnDestroy()
    {
        _planetModel.OnLeaving -= LeaveSpace;
        _faderModel.OnFadeStart -= Leave;
        _faderModel.OnReveal -= Arrive;
        _passportModel.OnStamped -= Celebrate;
        _playerStateModel.OnStateChanged -= ChooseArrival;
    }

    /// <summary>For a trip to a planet it starts long before everything is black.</summary>
    private void LeaveSpace() => DOVirtual.DelayedCall(LeaveDelay, PlayLeave, false).SetLink(gameObject);

    private void Leave()
    {
        if (!_planetModel.IsDeparting)
            PlayLeave();
    }

    private void PlayLeave() => _audioSource.PlayOneShot(_leave);

    private void Celebrate() => _audioSource.PlayOneShot(_newStamp);

    /// <summary>Without black the player has just seen how the planets were born, and that has its own sounds.</summary>
    private void ChooseArrival(PlayerState state)
    {
        _arrival = !_faderModel.IsFading ? null : state switch
        {
            PlayerState.Surface => _land,
            PlayerState.Space => _openSpace,
            _ => null
        };
    }

    private void Arrive()
    {
        if (_arrival != null)
            _audioSource.PlayOneShot(_arrival);
        _arrival = null;
    }
}
