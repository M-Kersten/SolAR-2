using UnityEngine;
using UnityEngine.Rendering;

/// <summary>
/// Applies the fog, ambient light and reflections of a planet surface while it is active,
/// and hands the previous values back when the player leaves.
/// Fog itself is switched on and off by the PlanetController.
/// </summary>
public class SurfaceEnvironmentView : MonoBehaviour
{
    [Header("Fog")]
    public Color FogColor = Color.white;
    public float FogDensity = .01f;

    [Header("Ambient light")]
    public Color SkyColor = Color.grey;
    public Color EquatorColor = Color.grey;
    public Color GroundColor = Color.grey;

    [Header("Reflections")]
    public Cubemap Reflection;

    private Color _fogColor;
    private float _fogDensity;
    private AmbientMode _ambientMode;
    private SphericalHarmonicsL2 _ambientProbe;
    private Color _skyColor;
    private Color _equatorColor;
    private Color _groundColor;
    private DefaultReflectionMode _reflectionMode;
    private Cubemap _reflection;

    private void OnEnable()
    {
        _fogColor = RenderSettings.fogColor;
        _fogDensity = RenderSettings.fogDensity;
        _ambientMode = RenderSettings.ambientMode;
        _ambientProbe = RenderSettings.ambientProbe;
        _skyColor = RenderSettings.ambientSkyColor;
        _equatorColor = RenderSettings.ambientEquatorColor;
        _groundColor = RenderSettings.ambientGroundColor;
        _reflectionMode = RenderSettings.defaultReflectionMode;
        _reflection = RenderSettings.customReflection as Cubemap;

        RenderSettings.fogColor = FogColor;
        RenderSettings.fogDensity = FogDensity;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = SkyColor;
        RenderSettings.ambientEquatorColor = EquatorColor;
        RenderSettings.ambientGroundColor = GroundColor;

        if (Reflection == null)
            return;

        RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
        RenderSettings.customReflection = Reflection;
    }

    private void OnDisable()
    {
        RenderSettings.fogColor = _fogColor;
        RenderSettings.fogDensity = _fogDensity;
        RenderSettings.ambientMode = _ambientMode;
        RenderSettings.ambientSkyColor = _skyColor;
        RenderSettings.ambientEquatorColor = _equatorColor;
        RenderSettings.ambientGroundColor = _groundColor;
        // skybox ambient lives in the probe, which is not recalculated when the mode is switched back
        RenderSettings.ambientProbe = _ambientProbe;
        RenderSettings.defaultReflectionMode = _reflectionMode;
        RenderSettings.customReflection = _reflection;
    }
}
