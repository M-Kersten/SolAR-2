using System;
using DG.Tweening;
using UnityEngine;

/// <summary>A brass bell on the counter. It glows softly while it waits for the player to ring it.</summary>
[RequireComponent(typeof(AudioSource))]
public class KioskBellView : MonoBehaviour
{
    private const float PressedDepth = .0065f;
    private const float SinkDuration = .06f;
    // The spring in the bell
    private const float ReturnDuration = .3f;
    private const float SpringFade = 20;
    private const float SpringSpeed = 38;
    private const float RockAngle = 2;
    /// <summary>When something lands on the counter, compared to a ring.</summary>
    private const float SmallRock = .3f;
    private const float RockSpeed = 40;
    private const float RockDuration = .7f;

    [SerializeField]
    private PropButton _target;

    [SerializeField, Tooltip("The part that goes down")]
    private Transform _button;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private Sequence _press;
    private Tween _rocking;
    private float _buttonHeight;

    public event Action OnRung;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _buttonHeight = _button.localPosition.y;
        _target.OnPointedAtChanged += isPointedAt => _glow.IsPointedAt = isPointedAt;
        _target.OnPressed += Ring;
    }

    public void SetEnabled(bool isEnabled) => _target.SetEnabled(isEnabled);

    /// <summary>Whether the bell asks for attention.</summary>
    public void SetWaiting(bool isWaiting) => _glow.IsWaiting = isWaiting;

    private void Ring()
    {
        _audioSource.PlayOneShot(_sound);
        _press.Kill();
        _press = DOTween.Sequence()
            .Append(_button.DOLocalMoveY(_buttonHeight - PressedDepth, SinkDuration).SetEase(Ease.InQuad))
            .Append(DOVirtual.Float(0, ReturnDuration, ReturnDuration, Spring).SetEase(Ease.Linear))
            .SetLink(gameObject);
        Rock(1);
        OnRung?.Invoke();
    }

    private void Spring(float time)
    {
        var depth = PressedDepth * Mathf.Exp(-SpringFade * time) * Mathf.Cos(SpringSpeed * time);
        _button.localPosition = new Vector3(_button.localPosition.x, _buttonHeight - depth, _button.localPosition.z);
    }

    /// <summary>Something heavy landed next to it.</summary>
    public void Shake() => Rock(SmallRock);

    private void Rock(float strength)
    {
        _rocking.Kill();
        _rocking = DOVirtual.Float(0, 1, RockDuration, time =>
        {
            var angle = strength * RockAngle * Mathf.Sin(time * RockSpeed) * (1 - time) * (1 - time);
            transform.localRotation = Quaternion.AngleAxis(angle, Vector3.forward);
        }).SetEase(Ease.Linear).SetLink(gameObject);
    }
}
