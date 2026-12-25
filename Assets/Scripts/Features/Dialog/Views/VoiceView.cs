using DG.Tweening;
using UnityEngine;

/// <summary>
/// The voice of who talks. It goes along with their mouth, so the sound comes from there. A line that has not been recorded
/// is silent, and lets the one before it finish. The two filters are what a small loudspeaker leaves of a voice.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(AudioHighPassFilter), typeof(AudioLowPassFilter))]
public class VoiceView : MonoBehaviour
{
    // Not all at once, or it sounds like a fault
    private const float FallSilentDuration = .18f;

    [SerializeField, Tooltip("Of the robot that flies along")]
    private Mouth _robot;

    private AudioSource _audioSource;
    private AudioHighPassFilter _highPass;
    private AudioLowPassFilter _lowPass;
    private DialogModel _dialogModel;
    private Mouth _speaker;
    private float _volume;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _highPass = GetComponent<AudioHighPassFilter>();
        _lowPass = GetComponent<AudioLowPassFilter>();
        _volume = _audioSource.volume;
        _dialogModel = App.Get<DialogModel>();
        _dialogModel.OnTalk += Speak;
        _dialogModel.OnFellSilent += FallSilent;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= Speak;
        _dialogModel.OnFellSilent -= FallSilent;
    }

    private void Speak(DialogItem dialog)
    {
        if (dialog.Sound == null)
            return;

        _speaker = _dialogModel.Speaker != null ? _dialogModel.Speaker : _robot;
        transform.position = _speaker.transform.position;
        _highPass.enabled = _lowPass.enabled = _speaker.IsRadio;
        _audioSource.DOKill();
        _audioSource.volume = _volume;
        _audioSource.clip = dialog.Sound;
        _audioSource.Play();
    }

    private void FallSilent()
    {
        if (_audioSource.isPlaying)
            _audioSource.DOFade(0, FallSilentDuration).OnComplete(_audioSource.Stop).SetLink(gameObject);
    }

    /// <summary>Whoever talks can leave with the place where they are. Then the voice stays where it was.</summary>
    private void Update()
    {
        if (_speaker != null)
            transform.position = _speaker.transform.position;
    }
}
