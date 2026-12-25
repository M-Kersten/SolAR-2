using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>The sun hums as long as the player holds it.</summary>
[RequireComponent(typeof(XRGrabInteractable))]
public class SunSoundView : MonoBehaviour
{
    private const float FadeDuration = .5f;

    [SerializeField]
    private AudioSource _grab;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _hum;

    private float _loudest;
    private bool _isHeld;

    private void Awake()
    {
        _loudest = _hum.volume;
        _hum.volume = 0;
        var interactable = GetComponent<XRGrabInteractable>();
        interactable.firstSelectEntered.AddListener(_ => Hold());
        interactable.lastSelectExited.AddListener(_ => _isHeld = false);
    }

    private void Hold()
    {
        _isHeld = true;
        _grab.Play();
        if (!_hum.isPlaying)
            _hum.Play();
    }

    private void Update()
    {
        _hum.volume = Mathf.MoveTowards(_hum.volume, _isHeld ? _loudest : 0, Time.deltaTime * _loudest / FadeDuration);
        if (_hum.volume <= 0 && _hum.isPlaying)
            _hum.Stop();
    }
}
