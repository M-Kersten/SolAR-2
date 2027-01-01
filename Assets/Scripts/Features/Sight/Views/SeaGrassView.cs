using UnityEngine;

/// <summary>
/// The seagrass next to the deck. When a sunbeam falls on it, its leaves make oxygen: small bubbles that grow, let go and rise.
/// After that a little of the sun stays, so it never stops for as long as the player is there. The shaders do the rest.
/// </summary>
public class SeaGrassView : MonoBehaviour
{
    private const float SunDuration = 2.4f;
    /// <summary>The bubbles need some time to grow, so they come a bit later than the sun.</summary>
    private const float BubblesDuration = 4;
    /// <summary>What stays of the sun and of the bubbles.</summary>
    private const float LeftOver = .4f;
    private const float PointedAtSun = .7f;
    /// <summary>Everywhere that the bubbles go, in metres. The shader puts them there.</summary>
    private static readonly Bounds Water = new(Vector3.up * 1.5f, new Vector3(7, 7, 7));

    private static readonly int GrassSun = Shader.PropertyToID("_GrassSun");
    private static readonly int BeamColor = Shader.PropertyToID("_Color");
    private static readonly int Glow = Shader.PropertyToID("_Glow");
    private static readonly int Shining = Shader.PropertyToID("_Shining");
    private static readonly int Share = Shader.PropertyToID("_Share");

    [SerializeField, Tooltip("On the leaves. Its origin is the middle of the sunbeam")]
    private Renderer _bubbles;

    [SerializeField]
    private Renderer _sunbeam;

    private Material _bubbleSkin;
    private Material _beamSkin;
    private Color _beamColor;
    private bool _isSunny;
    /// <summary>The player has seen it, and now something of it stays.</summary>
    private bool _isOver;
    private float _sun;
    private float _share;
    private float _shining;

    private void Awake()
    {
        _bubbles.localBounds = Water;
        // The same one that lights up when the player points at the grass
        _bubbleSkin = _bubbles.material;
        _beamSkin = _sunbeam.material;
        _beamColor = _beamSkin.GetColor(BeamColor);
        Darken();
    }

    private void OnDisable() => Shader.SetGlobalVector(GrassSun, Vector4.zero);

    private void OnDestroy() => Destroy(_beamSkin);

    /// <summary>The sun comes through the waves, right on the grass.</summary>
    public void Shine()
    {
        _isSunny = true;
        _isOver = false;
    }

    /// <summary>The player saw it, so the sun gets softer.</summary>
    public void Calm() => _isOver = true;

    /// <summary>As it was before the sun came.</summary>
    public void Darken()
    {
        _isSunny = _isOver = false;
        _sun = _share = _shining = 0;
        Show();
    }

    private void Update()
    {
        var goal = !_isSunny ? 0 : _isOver ? LeftOver : 1;
        _sun = Mathf.MoveTowards(_sun, goal, Time.deltaTime / SunDuration);
        _share = Mathf.MoveTowards(_share, goal, Time.deltaTime / BubblesDuration);
        if (_isSunny)
            _shining += Time.deltaTime;
        Show();
    }

    private void Show()
    {
        var sun = Mathf.SmoothStep(0, 1, Mathf.Max(_sun, _bubbleSkin.GetFloat(Glow) * PointedAtSun));
        Vector4 place = _bubbles.transform.position;
        place.w = sun;
        Shader.SetGlobalVector(GrassSun, place);
        _beamSkin.SetColor(BeamColor, _beamColor * sun);
        _sunbeam.enabled = sun > .001f;
        _bubbleSkin.SetFloat(Shining, _shining);
        _bubbleSkin.SetFloat(Share, _share);
        _bubbles.enabled = _share > 0;
    }
}
