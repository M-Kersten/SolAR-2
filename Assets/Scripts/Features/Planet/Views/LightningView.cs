using System.Collections;
using UnityEngine;

/// <summary>Lightning in the clouds on the dark side of a planet, now here and now there.</summary>
public class LightningView : MonoBehaviour
{
    private const float LongestPause = 4;
    private const float FadeTime = .08f;

    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");

    [SerializeField, Tooltip("The clouds that light up, one at a time")]
    private Renderer[] _clouds;

    private MaterialPropertyBlock _properties;

    private IEnumerator Start()
    {
        _properties = new MaterialPropertyBlock();
        foreach (var cloud in _clouds)
            cloud.enabled = false;

        while (true)
        {
            yield return LightningFlash.Pause(LongestPause);
            yield return Flash(_clouds[Random.Range(0, _clouds.Length)]);
        }
    }

    private IEnumerator Flash(Renderer cloud)
    {
        cloud.enabled = true;
        for (var time = 0f; time < LightningFlash.Duration; time += Time.deltaTime)
        {
            var color = cloud.sharedMaterial.GetColor(BaseColor);
            color.a *= LightningFlash.Strength(time, FadeTime);
            _properties.SetColor(BaseColor, color);
            cloud.SetPropertyBlock(_properties);
            yield return null;
        }

        cloud.enabled = false;
    }
}
