using UnityEngine;

/// <summary>A little moon that goes into the shadow of its planet, stays dark for a while, and comes out again.</summary>
[RequireComponent(typeof(Renderer))]
public class MoonInShadowView : MonoBehaviour
{
    // In seconds
    private const float InLight = 9;
    private const float InShadow = 5;
    private const float GoingUnder = 2.6f;
    /// <summary>There is always some light from the stars, and somebody who points at it wants to see something.</summary>
    private const float Darkest = .07f;

    private static readonly int Light = Shader.PropertyToID("_Light");

    private Material _moon;
    private float _brightness;
    private float _time;

    private void Awake()
    {
        _moon = GetComponent<Renderer>().material;
        _brightness = _moon.GetFloat(Light);
    }

    private void OnDestroy() => Destroy(_moon);

    private void Update()
    {
        _time = (_time + Time.deltaTime) % (InLight + GoingUnder + InShadow + GoingUnder);
        var isDark = Mathf.InverseLerp(InLight, InLight + GoingUnder, _time) * Mathf.InverseLerp(InLight + GoingUnder + InShadow + GoingUnder, InLight + GoingUnder + InShadow, _time);
        _moon.SetFloat(Light, _brightness * Mathf.Lerp(1, Darkest, Mathf.SmoothStep(0, 1, isDark)));
    }
}
