using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A thick key of an old machine. A lamp behind it goes on when the player points at it, and it sinks into its box when
/// they press it. A key that doesn't work stays dark, is worn grey and hardly moves.
/// </summary>
[RequireComponent(typeof(PropButton), typeof(AudioSource))]
public class MachineKey : MonoBehaviour
{
    // Along Z, away from the player
    private const float LitDepth = -.002f;
    private const float PressedDepth = .0125f;
    private const float StuckDepth = .003f;
    private const float LampDuration = .14f;
    private const float SinkDuration = .07f;
    private const float ReturnDuration = .19f;
    private const float StuckVolume = .4f;

    private static readonly int Lit = Shader.PropertyToID("_Lit");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int Faded = Shader.PropertyToID("_Faded");

    [SerializeField]
    private Renderer _cap;

    [SerializeField]
    private Renderer _lamp;

    [SerializeField, Tooltip("How the lamp colours the key itself")]
    private Color _glow = Color.white;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _pressSound;

    private AudioSource _audioSource;
    private PropButton _button;
    private Material _capMaterial;
    private Material _lampMaterial;
    private Tween _lampTween;
    private Tween _press;
    private float _light;
    private bool _isWorking = true;

    /// <summary>The player pressed the key, and it works.</summary>
    public event Action OnPressed;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _button = GetComponent<PropButton>();
        _capMaterial = _cap.material;
        _lampMaterial = _lamp.material;

        _button.OnPointedAtChanged += SwitchLamp;
        _button.OnPressed += Press;
        ShowLight(0);
    }

    private void OnDestroy()
    {
        Destroy(_capMaterial);
        Destroy(_lampMaterial);
    }

    public void SetEnabled(bool isEnabled) => _button.SetEnabled(isEnabled);

    /// <summary>Puts the key back as it was before the player touched it.</summary>
    public void Prepare(bool isWorking)
    {
        _isWorking = isWorking;
        _capMaterial.SetFloat(Faded, isWorking ? 0 : 1);
        _press.Kill();
        _lampTween.Kill();
        ShowLight(0);
        MoveCap(0, 0);
    }

    private void SwitchLamp(bool on)
    {
        // A key that did its work is switched off at once. It still finishes its movement, and its lamp stays on.
        if (_press.IsActive())
            return;

        if (on && _isWorking)
            _audioSource.PlayOneShot(_lampSound);

        _lampTween.Kill();
        _lampTween = DOVirtual.Float(_light, on && _isWorking ? 1 : 0, LampDuration, ShowLight).SetLink(gameObject);
        MoveCap(on && _isWorking ? LitDepth : 0, LampDuration);
    }

    private void ShowLight(float light)
    {
        _light = light;
        _lampMaterial.SetFloat(Lit, light);
        // An unlit lamp is only a transparent layer that costs time
        _lamp.enabled = light > 0;
        _capMaterial.SetColor(GlowColor, _glow * light);
    }

    private void Press()
    {
        _audioSource.PlayOneShot(_pressSound, _isWorking ? 1 : StuckVolume);
        _press = DOTween.Sequence()
            .Append(MoveCap(_isWorking ? PressedDepth : StuckDepth, SinkDuration).SetEase(Ease.InQuad))
            .Append(_cap.transform.DOLocalMoveZ(0, ReturnDuration).SetEase(Ease.OutQuad))
            .SetLink(gameObject);

        if (_isWorking)
            OnPressed?.Invoke();
    }

    private Tween MoveCap(float depth, float duration)
    {
        _cap.transform.DOKill();
        return _cap.transform.DOLocalMoveZ(depth, duration).SetEase(Ease.OutQuad).SetLink(gameObject);
    }
}
