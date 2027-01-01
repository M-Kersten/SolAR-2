using UnityEngine;

/// <summary>The clouds that close around the lookout deck, move past while it sails, and open again.</summary>
[RequireComponent(typeof(MeshRenderer))]
public class CloudBankView : MonoBehaviour
{
    /// <summary>From this much cloud on it goes at full speed. With less, a start or a stop is easy to see, so it is slow.</summary>
    private const float FullSpeedCover = .6f;

    private static readonly int LightProperty = Shader.PropertyToID("_Light");
    private static readonly int ShadeProperty = Shader.PropertyToID("_Shade");
    private static readonly int CoverProperty = Shader.PropertyToID("_Cover");
    private static readonly int FirstProperty = Shader.PropertyToID("_First");
    private static readonly int TravelledProperty = Shader.PropertyToID("_Travelled");

    /// <summary>What is closer to the player than the clouds takes their color, as in a real cloud. For every shader.</summary>
    private static readonly int CloudAirProperty = Shader.PropertyToID("_CloudAir");

    [SerializeField, Tooltip("How fast the clouds come past, in metres per second. Faster can make the player dizzy")]
    private float _speed = 1.6f;

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _properties;
    private Color _middle;

    /// <summary>A part of its normal speed.</summary>
    public float Pace { get; set; } = 1;

    /// <summary>In metres, in the world.</summary>
    public Vector3 Travelled { get; private set; }

    /// <summary>How the clouds come past, 1 metre long at full speed.</summary>
    public Vector3 Wind { get; private set; }

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = false;
        _properties = new MaterialPropertyBlock();
    }

    private void OnDisable() => Shader.SetGlobalVector(CloudAirProperty, Vector4.zero);

    public void SetColors(Color light, Color dark)
    {
        _middle = Color.Lerp(light.linear, dark.linear, .5f);
        _properties.SetColor(LightProperty, light);
        _properties.SetColor(ShadeProperty, dark);
    }

    /// <summary>Moves the clouds. Call it every frame. The deck sails into them and out of them with its front first.</summary>
    /// <param name="cover">0 = nothing, 1 = nothing else to see</param>
    /// <param name="heading">Where the deck sails to</param>
    /// <param name="isOpening">The deck comes out of the clouds</param>
    public void Sail(float cover, Vector3 heading, bool isOpening)
    {
        // It starts and stops together with the clouds, so there is never a jerk
        Wind = -heading * Mathf.SmoothStep(0, 1, cover / FullSpeedCover);
        Travelled -= Wind * (_speed * Pace * Time.deltaTime);
        _properties.SetFloat(CoverProperty, cover);
        _properties.SetVector(FirstProperty, isOpening ? -heading : heading);
        _properties.SetVector(TravelledProperty, Travelled);
        _renderer.SetPropertyBlock(_properties);
        _renderer.enabled = cover > 0;
        Shader.SetGlobalVector(CloudAirProperty, new Vector4(_middle.r, _middle.g, _middle.b, cover));
    }
}
