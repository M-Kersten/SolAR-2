using UnityEngine;

/// <summary>A soft light around a small prop. It breathes while the prop waits for the player, and gets brighter when they point at it.</summary>
[RequireComponent(typeof(Renderer))]
public class PropGlow : MonoBehaviour
{
    private const float SoftGlow = .28f;
    private const float GlowBreath = .22f;
    private const float BreathSpeed = 2.6f;
    private const float PointedAtGlow = .9f;
    private const float GlowSpeed = 14;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    private Renderer _renderer;
    private Material _material;
    private float _strength;

    public bool IsPointedAt { get; set; }
    /// <summary>Whether the prop asks for attention.</summary>
    public bool IsWaiting { get; set; }

    private void Awake()
    {
        _renderer = GetComponent<Renderer>();
        _material = _renderer.material;
    }

    private void OnDestroy() => Destroy(_material);

    private void Update()
    {
        var breath = SoftGlow + GlowBreath * Mathf.Sin(Time.time * BreathSpeed);
        var goal = IsPointedAt ? PointedAtGlow : IsWaiting ? breath : 0;
        _strength = Mathf.Lerp(_strength, goal, Smoothing.Step(GlowSpeed));
        _renderer.enabled = _strength > .005f;
        _material.SetFloat(Strength, _strength);
    }
}
