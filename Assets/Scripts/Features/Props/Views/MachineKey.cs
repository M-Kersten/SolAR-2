using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A thick key of an old machine. A lamp behind it goes on when the player points at it, and it sinks into its box when
/// they press it. It comes back up, or stays down like the pressed button of an old radio. A key that doesn't work stays
/// dark, is worn grey and hardly moves.
/// </summary>
[RequireComponent(typeof(PropButton), typeof(AudioSource))]
public class MachineKey : MonoBehaviour
{
    // Along Z, away from the player
    private const float StuckDepth = .003f;
    private const float LampDuration = .14f;
    private const float SinkDuration = .07f;
    private const float ReturnDuration = .19f;
    private const float StuckVolume = .4f;
    // The lamp of a key that is on, compared to one that the player points at
    private const float RestingLight = .8f;

    private static readonly int Lit = Shader.PropertyToID("_Lit");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int Faded = Shader.PropertyToID("_Faded");

    [SerializeField]
    private Renderer _cap;

    [SerializeField]
    private Renderer _lamp;

    [SerializeField, Tooltip("How the lamp colours the key itself")]
    private Color _glow = Color.white;

    [SerializeField, Tooltip("How far it comes up while the player points at it, in metres")]
    private float _lift = .002f;

    [SerializeField, Tooltip("How far it goes in while the player presses it, in metres")]
    private float _pressedDepth = .0125f;

    [SerializeField, Tooltip("How far it is in when it stays down, in metres")]
    private float _downDepth = .0075f;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _pressSound;

    private AudioSource _audioSource;
    private PropButton _button;
    private Material _capMaterial;
    private Material _lampMaterial;
    private Tween _fade;
    private Tween _movement;
    private float _light;
    private bool _isDown;
    private bool _isLampOn;
    private bool _isPointedAt;
    private bool _isSinking;
    private bool _isWorking = true;

    /// <summary>The player pressed the key, and it works.</summary>
    public event Action OnPressed;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _button = GetComponent<PropButton>();
        _capMaterial = _cap.material;
        _lampMaterial = _lamp.material;

        _button.OnPointedAtChanged += PointAt;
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
        _isDown = _isLampOn = _isSinking = false;
        _capMaterial.SetFloat(Faded, isWorking ? 0 : 1);
        Settle(0);
    }

    /// <summary>How the key is when the player leaves it alone.</summary>
    public void Rest(bool isDown, bool isLampOn)
    {
        _isDown = isDown;
        _isLampOn = isLampOn;
        SettleUnlessSinking(LampDuration);
    }

    private void PointAt(bool isPointedAt)
    {
        _isPointedAt = isPointedAt;
        if (isPointedAt && _isWorking)
            _audioSource.PlayOneShot(_lampSound);

        SettleUnlessSinking(LampDuration);
    }

    private void Press()
    {
        _audioSource.PlayOneShot(_pressSound, _isWorking ? 1 : StuckVolume);
        _isSinking = true;
        Move(_isWorking ? _pressedDepth : StuckDepth, SinkDuration)
            .SetEase(Ease.InQuad)
            .OnComplete(() =>
            {
                _isSinking = false;
                Settle(ReturnDuration);
            });

        if (_isWorking)
            OnPressed?.Invoke();
    }

    /// <summary>A key that did its work can be switched off at once. It still finishes its movement.</summary>
    private void SettleUnlessSinking(float duration)
    {
        if (!_isSinking)
            Settle(duration);
    }

    private void Settle(float duration)
    {
        var isLit = _isPointedAt && _isWorking;
        Move((_isDown ? _downDepth : 0) - (isLit ? _lift : 0), duration).SetEase(Ease.OutQuad);

        _fade.Kill();
        _fade = DOVirtual.Float(_light, isLit ? 1 : _isLampOn ? RestingLight : 0, duration, ShowLight).SetLink(gameObject);
    }

    private Tween Move(float depth, float duration)
    {
        _movement.Kill();
        _movement = _cap.transform.DOLocalMoveZ(depth, duration).SetLink(gameObject);
        return _movement;
    }

    private void ShowLight(float light)
    {
        _light = light;
        _lampMaterial.SetFloat(Lit, light);
        // An unlit lamp is only a transparent layer that costs time
        _lamp.enabled = light > 0;
        _capMaterial.SetColor(GlowColor, _glow * light);
    }
}
