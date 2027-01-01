using System;
using UnityEngine;

/// <summary>
/// The painted evening becomes a clear night. The dark comes down from the top of the sky, the last light goes out low in the
/// west, and the stars come out, the brightest ones first. The windows of the house stay lit.
/// </summary>
public class NightfallView : MonoBehaviour
{
    /// <summary>A mesh of the evening, and what is left of it when only the lanterns still shine on it.</summary>
    [Serializable]
    private struct Shape
    {
        public Mesh Evening;
        public Mesh Night;
    }

    private static readonly int Nightfall = Shader.PropertyToID("_Nightfall");
    private static readonly int StarlightOnLand = Shader.PropertyToID("_Starlight");
    private static readonly int Out = Shader.PropertyToID("_Out");

    /// <summary>When it is this dark, the first star comes out.</summary>
    private const float FirstStar = .35f;
    private const float StarlightSpeed = 1.2f;

    [SerializeField, Tooltip("The sky of the evening, with a night that can come over it")]
    private Material _sky;

    [SerializeField, Tooltip("The narrow rim of sky around the trees, with the same night")]
    private Material _rim;

    [SerializeField, Tooltip("All stars that are too faint for the evening")]
    private Renderer _stars;

    [Header("Nobody sees these in the dark, and this is the heaviest sight of the whole journey")]
    [SerializeField, Tooltip("Plants of which only those that catch the light stay")]
    private Shape[] _plants = { };

    [SerializeField, Tooltip("What is not drawn at night")]
    private Material[] _eveningOnly = { };

    [Header("Light on the deck and on everybody")]
    [SerializeField, Tooltip("Of the night")]
    private Color _color = new(.52f, .66f, 1);

    [SerializeField, Tooltip("With only the stars in the sky")]
    private float _darkest = .16f;

    [SerializeField, Tooltip("With everybody in the sky")]
    private float _brightest = .5f;

    [SerializeField]
    private Color _fromAbove = new(.1f, .13f, .2f);

    [SerializeField]
    private Color _fromBelow = new(.16f, .13f, .11f);

    [SerializeField, Tooltip("From all sides, with only the stars in the sky. Measured in the painting")]
    private PlaceLight _around;

    private PaintedStopView _stop;
    private SailingDeckView _deck;
    private MaterialPropertyBlock _look;
    private (Color Light, float Brightness, Color Above, Color Below, PlaceLight Around) _evening;
    private float _night;
    private float _starlight;
    private bool _isDark;

    /// <summary>From 0 to 1: how much light comes from everybody in the sky.</summary>
    public float Starlight { get; set; }

    /// <param name="stop">Where it is evening</param>
    public void Begin(PaintedStopView stop)
    {
        _stop = stop;
        _deck = stop.GetComponentInParent<SailingDeckView>();
        _look = new MaterialPropertyBlock();
        _evening = (stop.Light.color, stop.Brightness, stop.FromAbove, stop.FromBelow, stop.LightAround);
        // It looks the same until the night comes
        _stop.Sky = RenderSettings.skybox = _sky;
        foreach (var part in stop.Painting.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (part.sharedMaterial != null && part.sharedMaterial.shader == _rim.shader)
                part.sharedMaterial = _rim;
        }

        Show(0);
    }

    // The other places on the planet have no night
    private void OnDestroy()
    {
        Shader.SetGlobalFloat(Nightfall, 0);
        Shader.SetGlobalFloat(StarlightOnLand, 0);
        if (_stop != null)
            ShowDark(false);
    }

    /// <param name="night">From 0, the evening, to 1</param>
    public void Show(float night)
    {
        _night = night;
        Shader.SetGlobalFloat(Nightfall, night);
        _look.SetFloat(Out, Mathf.InverseLerp(FirstStar, 1, night));
        _stars.SetPropertyBlock(_look);
        _stars.enabled = night > FirstStar;
        ShowDark(night >= 1);
        ShowLight();
    }

    /// <summary>Only when it is as dark as it gets, so nobody sees them go.</summary>
    private void ShowDark(bool isDark)
    {
        if (_isDark == isDark)
            return;

        _isDark = isDark;
        foreach (var part in _stop.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (Array.IndexOf(_eveningOnly, part.sharedMaterial) >= 0)
                part.enabled = !isDark;
            else if (part.TryGetComponent<MeshFilter>(out var filter))
                filter.sharedMesh = Swap(filter.sharedMesh, isDark);
        }
    }

    private Mesh Swap(Mesh mesh, bool isDark)
    {
        foreach (var plant in _plants)
        {
            if (mesh != null && mesh == (isDark ? plant.Evening : plant.Night))
                return isDark ? plant.Night : plant.Evening;
        }

        return mesh;
    }

    private void Update()
    {
        if (_stop == null || Mathf.Approximately(_starlight, Starlight))
            return;

        _starlight = Mathf.MoveTowards(_starlight, Starlight, Time.deltaTime / StarlightSpeed);
        ShowLight();
    }

    private void ShowLight()
    {
        _stop.Light.color = Color.Lerp(_evening.Light, _color, _night);
        _stop.Brightness = Mathf.Lerp(_evening.Brightness, Mathf.Lerp(_darkest, _brightest, _starlight), _night);
        var sky = 1 + _starlight;
        _stop.FromAbove = Color.Lerp(_evening.Above, _fromAbove * sky, _night);
        _stop.FromBelow = Color.Lerp(_evening.Below, _fromBelow, _night);
        _stop.LightAround = PlaceLight.Lerp(_evening.Around, PlaceLight.Lerp(default, _around, sky), _night);
        Shader.SetGlobalFloat(StarlightOnLand, _starlight * _night);
        _deck.ShowLight();
    }
}
