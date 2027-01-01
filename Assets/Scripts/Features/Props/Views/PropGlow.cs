using UnityEngine;

/// <summary>A soft light around a small prop. It breathes while the prop waits for the player, and gets brighter when they point at it.</summary>
[RequireComponent(typeof(Renderer))]
public class PropGlow : MonoBehaviour
{
    // It comes up shortly and rests long, like something that breathes in its sleep
    private const float SoftGlow = .2f;
    private const float GlowBreath = .32f;
    private const float BreathSpeed = 2.1f;
    private const float BreathShape = 3;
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
        var breath = SoftGlow + GlowBreath * Mathf.Pow(.5f + .5f * Mathf.Sin(Time.time * BreathSpeed), BreathShape);
        var goal = IsPointedAt ? PointedAtGlow : IsWaiting ? breath : 0;
        _strength = Mathf.Lerp(_strength, goal, Smoothing.Step(GlowSpeed));
        _renderer.enabled = _strength > .005f;
        _material.SetFloat(Strength, _strength);
    }
}
