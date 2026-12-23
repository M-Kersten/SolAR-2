using System;
using DG.Tweening;
using UnityEngine;

/// <summary>A brass bell on the counter. It glows softly while it waits for the player to ring it.</summary>
[RequireComponent(typeof(AudioSource))]
public class KioskBellView : MonoBehaviour
{
    private const float PressedDepth = .0065f;
    private const float SinkDuration = .06f;
    private const float ReturnDuration = .16f;
    private const float RockAngle = 2;
    private const float RockSpeed = 40;
    private const float RockDuration = .7f;

    private const float SoftGlow = .28f;
    private const float GlowBreath = .22f;
    private const float BreathSpeed = 2.6f;
    private const float PointedAtGlow = .9f;
    private const float GlowSpeed = 14;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField]
    private PropButton _target;

    [SerializeField, Tooltip("The part that goes down")]
    private Transform _button;

    [SerializeField]
    private Renderer _glow;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private Material _glowMaterial;
    private Sequence _press;
    private float _buttonHeight;
    private float _strength;
    private bool _isPointedAt;
    private bool _isWaiting;

    public event Action OnRung;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _glowMaterial = _glow.material;
        _buttonHeight = _button.localPosition.y;
        _target.OnPointedAtChanged += isPointedAt => _isPointedAt = isPointedAt;
        _target.OnPressed += Ring;
    }

    private void OnDestroy() => Destroy(_glowMaterial);

    public void SetEnabled(bool isEnabled) => _target.SetEnabled(isEnabled);

    /// <summary>Whether the bell asks for attention.</summary>
    public void SetWaiting(bool isWaiting) => _isWaiting = isWaiting;

    private void Update()
    {
        var breath = SoftGlow + GlowBreath * Mathf.Sin(Time.time * BreathSpeed);
        var goal = _isPointedAt ? PointedAtGlow : _isWaiting ? breath : 0;
        _strength = Mathf.Lerp(_strength, goal, Smoothing.Step(GlowSpeed));
        _glow.enabled = _strength > .005f;
        _glowMaterial.SetFloat(Strength, _strength);
    }

    private void Ring()
    {
        _audioSource.PlayOneShot(_sound);
        _press.Kill();
        _press = DOTween.Sequence()
            .Append(_button.DOLocalMoveY(_buttonHeight - PressedDepth, SinkDuration).SetEase(Ease.InQuad))
            .Append(_button.DOLocalMoveY(_buttonHeight, ReturnDuration).SetEase(Ease.OutQuad))
            .Insert(0, DOVirtual.Float(0, 1, RockDuration, Rock).SetEase(Ease.Linear))
            .SetLink(gameObject);
        OnRung?.Invoke();
    }

    private void Rock(float time)
    {
        var angle = RockAngle * Mathf.Sin(time * RockSpeed) * (1 - time) * (1 - time);
        transform.localRotation = Quaternion.AngleAxis(angle, Vector3.forward);
    }
}
