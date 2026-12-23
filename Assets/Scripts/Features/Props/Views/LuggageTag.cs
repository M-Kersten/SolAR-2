using System;
using DG.Tweening;
using UnityEngine;

/// <summary>A paper tag with the name of what the player points at. It dangles from it on twine.</summary>
[RequireComponent(typeof(AudioSource))]
public class LuggageTag : MonoBehaviour
{
    // Beyond this distance the tag grows, so it stays readable
    private const float ReadableDistance = 1.2f;
    private const float AppearDuration = .26f;
    private const float DisappearDuration = .14f;
    private const float SwingDuration = 1.6f;
    private const float SwingAngle = 19;
    private const float SwingSpeed = 17;

    [SerializeField, Tooltip("Everything that the player sees, hanging from this object")]
    private Transform _visuals;

    [SerializeField]
    private PropWords _name;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private PlayerRig _playerRig;
    private Component _owner;
    private Func<Vector3> _place;
    private Tween _swing;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _playerRig = App.Get<PlayerRig>();
    }

    private void Start()
    {
        _visuals.localScale = Vector3.zero;
        _visuals.gameObject.SetActive(false);
    }

    /// <summary>Hangs the tag on its owner, in a place that can move.</summary>
    public void Hang(Component owner, Func<Vector3> place, ScriptableObject about)
    {
        _owner = owner;
        _place = place;
        Follow();
        transform.FacePlayerUpright(_playerRig.Camera);
        _name.Show(about);

        _visuals.gameObject.SetActive(true);
        _visuals.DOKill();
        _visuals.DOScale(1, AppearDuration).SetEase(Ease.OutCubic).SetLink(gameObject);
        _audioSource.PlayOneShot(_sound);

        _swing.Kill();
        _swing = DOVirtual.Float(0, 1, SwingDuration, time =>
        {
            var angle = SwingAngle * Mathf.Cos(time * SwingSpeed) * (1 - time) * (1 - time);
            _visuals.localRotation = Quaternion.AngleAxis(angle, Vector3.forward);
        }).SetEase(Ease.Linear).SetLink(gameObject);
    }

    public void Remove()
    {
        if (!_visuals.gameObject.activeSelf)
            return;

        _visuals.DOKill();
        _visuals.DOScale(0, DisappearDuration)
            .SetEase(Ease.InQuad)
            .OnComplete(() => _visuals.gameObject.SetActive(false))
            .SetLink(gameObject);
    }

    private void Update()
    {
        // Also while it disappears, or it would lose its place
        if (_owner != null && _visuals.gameObject.activeSelf)
            Follow();
    }

    private void Follow()
    {
        transform.position = _place();
        var distance = Vector3.Distance(transform.position, _playerRig.Camera.transform.position);
        transform.localScale = Vector3.one * Mathf.Max(1, distance / ReadableDistance);
    }
}
