using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A key that tips over: "Off" on the left, "On" on the right. The half that is chosen is low. The lamp behind "On" shows
/// that it is on, and the lamp behind the whole key that the player points at it.
/// </summary>
[RequireComponent(typeof(PropButton), typeof(AudioSource))]
public class RockerKey : MonoBehaviour
{
    private const float Tilt = 9.5f;
    // It gives way a little under the pointer
    private const float PointedAtTilt = .86f;
    private const float TipDuration = .08f;
    // It hits the box, and comes back a little once. In degrees
    private const float Bounce = 1.3f;
    private const float BounceDuration = .07f;
    private const float LampDuration = .14f;
    private const float OnLight = .85f;
    private const float PointedAtLight = .6f;

    private static readonly int Lit = Shader.PropertyToID("_Lit");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");

    [SerializeField]
    private Renderer _cap;

    [SerializeField, Tooltip("Behind the whole key")]
    private Renderer _lamp;

    [SerializeField, Tooltip("Behind the half that says On")]
    private Renderer _onLamp;

    [SerializeField, Tooltip("How the lamp colours the half that says On")]
    private Color _glow = Color.white;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _pressSound;

    private AudioSource _audioSource;
    private PropButton _button;
    private Material _capMaterial;
    private Material _lampMaterial;
    private Material _onLampMaterial;
    private Tween _fade;
    private Sequence _movement;
    private float _light;
    private float _onLight;
    private bool _isLampOn;
    private bool _isOn;
    private bool _isPointedAt;

    public event Action OnPressed;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _button = GetComponent<PropButton>();
        _capMaterial = _cap.material;
        _lampMaterial = _lamp.material;
        _onLampMaterial = _onLamp.material;

        _button.OnPointedAtChanged += PointAt;
        _button.OnPressed += Press;
        ShowLight(0, 0);
    }

    private void OnDestroy()
    {
        Destroy(_capMaterial);
        Destroy(_lampMaterial);
        Destroy(_onLampMaterial);
    }

    public void SetEnabled(bool isEnabled) => _button.SetEnabled(isEnabled);

    /// <summary>How the key is when the player leaves it alone.</summary>
    public void Rest(bool isOn, bool isLampOn)
    {
        var tips = _isOn != isOn;
        _isOn = isOn;
        _isLampOn = isLampOn;
        Settle(TipDuration, tips ? Bounce : 0);
    }

    private void PointAt(bool isPointedAt)
    {
        _isPointedAt = isPointedAt;
        if (isPointedAt)
            _audioSource.PlayOneShot(_lampSound);

        Settle(LampDuration);
    }

    private void Press()
    {
        _audioSource.PlayOneShot(_pressSound);
        OnPressed?.Invoke();
    }

    private void Settle(float duration, float bounce = 0)
    {
        // The right half goes away from the player when it is on
        var angle = (_isOn ? -Tilt : Tilt) * (_isPointedAt ? PointedAtTilt : 1);
        _movement.Kill();
        _movement = DOTween.Sequence()
            .Append(_cap.transform.DOLocalRotate(Vector3.up * angle, duration).SetEase(Ease.InQuad))
            .SetLink(gameObject);
        if (bounce > 0)
        {
            var back = Vector3.up * (angle - Mathf.Sign(angle) * bounce);
            _movement.Append(_cap.transform.DOLocalRotate(back, BounceDuration / 2).SetEase(Ease.OutQuad))
                .Append(_cap.transform.DOLocalRotate(Vector3.up * angle, BounceDuration / 2).SetEase(Ease.InQuad));
        }

        var (light, onLight) = (_light, _onLight);
        var newLight = _isPointedAt ? PointedAtLight : 0;
        var newOnLight = _isLampOn ? OnLight : 0;
        _fade.Kill();
        _fade = DOVirtual.Float(0, 1, LampDuration, time => ShowLight(Mathf.Lerp(light, newLight, time), Mathf.Lerp(onLight, newOnLight, time)))
            .SetLink(gameObject);
    }

    private void ShowLight(float light, float onLight)
    {
        _light = light;
        _onLight = onLight;
        _lampMaterial.SetFloat(Lit, light);
        _onLampMaterial.SetFloat(Lit, onLight);
        // An unlit lamp is only a transparent layer that costs time
        _lamp.enabled = light > 0;
        _onLamp.enabled = onLight > 0;
        _capMaterial.SetColor(GlowColor, _glow * onLight);
    }
}
