using UnityEngine;

/// <summary>
/// The net of sunlight that waves throw on the bottom of the sea. It is painted at three moments, and here one changes into
/// the next, so it seems to flow.
/// </summary>
public class WaterLightView : MonoBehaviour
{
    private const int Moments = 3;

    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField, Tooltip("Time for all three moments, in seconds")]
    private float _round = 4.6f;

    [SerializeField]
    private float _strength = 1;

    [SerializeField, Tooltip("The same light on the signs and on the robot. It goes up and down a little")]
    private Color _shine = new(.05f, .10f, .11f);

    private void OnDisable()
    {
        Shader.SetGlobalVector(StrikeLight, Vector4.zero);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
    }

    private void Update()
    {
        var light = Vector4.zero;
        for (var i = 0; i < Moments; i++)
        {
            // The three together are always equally bright
            var wave = Mathf.Cos((Time.time / _round - (float)i / Moments) * 2 * Mathf.PI);
            light[i] = _strength * (1 + wave) / Moments * 1.5f;
        }

        Shader.SetGlobalVector(StrikeLight, light);
        Shader.SetGlobalVector(PassingLight, _shine * (.8f + .2f * Mathf.Sin(Time.time * 1.7f)));
    }
}
