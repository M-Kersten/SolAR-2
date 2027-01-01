using System.Collections;
using UnityEngine;

/// <summary>
/// The shadow of a moon around the player. Now and then its edge comes close: the sun starts to come out from behind the moon,
/// and its light rolls over the clouds. That light is painted, together with when it gets where, so here it only has to
/// come and go.
/// </summary>
[RequireComponent(typeof(PaintedStopView))]
public class MovingShadowView : MonoBehaviour
{
    private const float FirstPause = 10;
    private const float ShortestPause = 13;
    private const float LongestPause = 20;
    private const float ComingTime = 9;
    private const float StayingTime = 3;
    private const float LeavingTime = 8;

    private static readonly int SunlightReach = Shader.PropertyToID("_SunlightReach");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");
    private static readonly int Sun = Shader.PropertyToID("_Sun");

    [SerializeField, Tooltip("The moon in front of the sun")]
    private Renderer _eclipse;

    [SerializeField, Range(0, 1.2f), Tooltip("How far the light comes. Around .5 it reaches the clouds next to the deck")]
    private float _furthestReach = .56f;

    [SerializeField, Tooltip("The strength of the sun when the light is closest. The rest of the time it is the light from outside the shadow")]
    private float _brightestSun = 1.1f;

    [SerializeField, Tooltip("Sunlight from the clouds on the deck, the signs and the wisps")]
    private Vector4 _shine = new(.34f, .30f, .24f, 0);

    [Header("The sun behind the moon, which has a radius of 1")]
    [SerializeField, Tooltip("From the middle of the moon, deep in the shadow")]
    private Vector2 _hiddenSun = new(-.30f, -.17f);

    [SerializeField, Tooltip("When the light is closest")]
    private Vector2 _risingSun = new(-.86f, -.50f);

    [SerializeField]
    private float _sunRadius = .172f;

    private PaintedStopView _stop;
    private MaterialPropertyBlock _properties;
    private float _darkness;

    /// <summary>The player looks at something that can only be seen in the dark, so the light has to wait.</summary>
    public bool IsHeld { get; set; }

    private void Awake()
    {
        _stop = GetComponent<PaintedStopView>();
        _properties = new MaterialPropertyBlock();
    }

    private IEnumerator Start()
    {
        _darkness = _stop.Brightness;
        Show(0);
        // Time to sail out of the clouds and to hear where this is
        yield return new WaitForSeconds(FirstPause);

        while (true)
        {
            yield return Move(0, 1, ComingTime);
            yield return Move(1, 1, StayingTime);
            yield return Move(1, 0, LeavingTime);
            yield return new WaitForSeconds(Random.Range(ShortestPause, LongestPause));
        }
    }

    private void OnDestroy()
    {
        Shader.SetGlobalFloat(SunlightReach, 0);
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
    }

    private IEnumerator Move(float from, float to, float duration)
    {
        for (var time = 0f; time < duration; time += IsHeld && to > from ? 0 : Time.deltaTime)
        {
            Show(Mathf.SmoothStep(from, to, time / duration));
            yield return null;
        }

        Show(to);
    }

    /// <param name="closeness">Of the edge of the shadow: 0 = far away, 1 = as close as it comes</param>
    private void Show(float closeness)
    {
        var sun = Vector2.Lerp(_hiddenSun, _risingSun, closeness);
        // A small sun, so the edge of the moon is nearly straight there
        var visible = Mathf.Clamp01((sun.magnitude + _sunRadius - 1) / (2 * _sunRadius));
        _properties.SetVector(Sun, new Vector4(sun.x, sun.y, _sunRadius, visible));
        _eclipse.SetPropertyBlock(_properties);

        Shader.SetGlobalFloat(SunlightReach, _furthestReach * closeness);

        // The clouds near the deck are the last ones in the light
        var here = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.55f, 1, closeness));
        _stop.Brightness = Mathf.Lerp(_darkness, _brightestSun, here);
        Shader.SetGlobalVector(PassingLight, _shine * (here * (1 - _stop.Clouds)));
    }
}
