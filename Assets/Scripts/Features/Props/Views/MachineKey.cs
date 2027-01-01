using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A thick key of an old machine. A lamp behind it goes on when the player points at it, and it sinks into its box when
/// they press it. A spring brings it back up, or it stays down like the pressed button of an old radio. A key that doesn't work stays
/// dark, is worn grey and hardly moves.
/// </summary>
[RequireComponent(typeof(PropButton), typeof(AudioSource))]
public class MachineKey : MonoBehaviour
{
    // Along Z, away from the player
    private const float StuckDepth = .003f;
    private const float LiftDuration = .14f;
    private const float SinkDuration = .07f;
    // The spring under the key: up in .07 seconds, a tenth too far, and still again
    private const float ReturnDuration = .3f;
    private const float SpringFade = 18;
    private const float SpringSpeed = 24;
    // A bulb is hot at once, and then glows on for a moment. In seconds, until a third is left
    private const float LampWarms = .05f;
    private const float LampCools = .17f;
    private const float LampFade = 5;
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
    /// <summary>The player pressed the key, but it is worn out.</summary>
    public event Action OnStuck;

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
        _movement.Kill();
        _fade.Kill();
        _cap.transform.localPosition = Vector3.zero;
        ShowLight(0);
    }

    /// <summary>How the key is when the player leaves it alone.</summary>
    public void Rest(bool isDown, bool isLampOn)
    {
        _isDown = isDown;
        _isLampOn = isLampOn;
        SettleUnlessSinking();
    }

    private void PointAt(bool isPointedAt)
    {
        _isPointedAt = isPointedAt;
        if (isPointedAt && _isWorking)
            _audioSource.PlayOneShot(_lampSound);

        SettleUnlessSinking();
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
                SwitchLamp();
                SpringBack();
            });

        if (_isWorking)
            OnPressed?.Invoke();
        else
            OnStuck?.Invoke();
    }

    /// <summary>A key that did its work can be switched off at once. It still finishes its movement.</summary>
    private void SettleUnlessSinking()
    {
        if (_isSinking)
            return;

        SwitchLamp();
        Move(RestingDepth, LiftDuration).SetEase(Ease.OutQuad);
    }

    private bool IsLit => _isPointedAt && _isWorking;
    private float RestingDepth => (_isDown ? _downDepth : 0) - (IsLit ? _lift : 0);

    private void SpringBack()
    {
        var goal = RestingDepth;
        var depth = _cap.transform.localPosition.z - goal;
        _movement.Kill();
        _movement = DOVirtual.Float(0, ReturnDuration, ReturnDuration, time =>
        {
            var spring = Mathf.Exp(-SpringFade * time) * Mathf.Cos(SpringSpeed * time);
            _cap.transform.localPosition = Vector3.forward * (goal + depth * spring);
        }).SetEase(Ease.Linear).SetLink(gameObject);
    }

    private void SwitchLamp()
    {
        var goal = IsLit ? 1 : _isLampOn ? RestingLight : 0;
        var start = _light;
        var speed = goal > start ? LampWarms : LampCools;
        _fade.Kill();
        if (Mathf.Approximately(goal, start))
            return;

        _fade = DOVirtual.Float(0, LampFade, LampFade * speed, time => ShowLight(goal + (start - goal) * Mathf.Exp(-time)))
            .SetEase(Ease.Linear)
            .OnComplete(() => ShowLight(goal))
            .SetLink(gameObject);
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
        _capMaterial.SetColor(GlowColor, Glow(light));
    }

    /// <summary>The less light a bulb gives, the redder it is.</summary>
    private Color Glow(float light)
    {
        var heat = Mathf.Min(1, light / RestingLight);
        return new Color(_glow.r * light, _glow.g * light * Mathf.Sqrt(heat), _glow.b * light * heat);
    }
}
