using UnityEngine;

/// <summary>The light on the lookout deck: from the sky and the clouds around it, and from its own lanterns when it is dark.</summary>
public class DeckLightView : MonoBehaviour
{
    private const float LightingTime = .7f;

    private static readonly int SkyColor = Shader.PropertyToID("_SkyColor");
    private static readonly int GroundColor = Shader.PropertyToID("_GroundColor");
    private static readonly int Lit = Shader.PropertyToID("_Lit");

    [SerializeField, Tooltip("The parts of the deck")]
    private Renderer[] _deck;

    [SerializeField, Tooltip("The glow around the lanterns")]
    private Renderer[] _glows;

    [SerializeField, Range(0, 1), Tooltip("How much light there is on the deck in the middle of a cloud, from all sides")]
    private float _lightInClouds = .42f;

    private MaterialPropertyBlock _deckProperties;
    private MaterialPropertyBlock _glowProperties;
    private float _lit;
    private bool _isDark;

    private void Awake()
    {
        _deckProperties = new MaterialPropertyBlock();
        _glowProperties = new MaterialPropertyBlock();
        ShowGlow();
    }

    private void Update()
    {
        var lit = Mathf.MoveTowards(_lit, _isDark ? 1 : 0, Time.deltaTime / LightingTime);
        if (Mathf.Approximately(lit, _lit))
            return;

        _lit = lit;
        ShowGlow();
    }

    /// <param name="stop">Where the deck is</param>
    /// <param name="cloudColor">Of the clouds that it sails through</param>
    /// <param name="cover">How thick those are: 0 = nothing, 1 = nothing else to see</param>
    public void Show(PaintedStopView stop, Color cloudColor, float cover)
    {
        _isDark = stop.IsDark;
        var inClouds = cloudColor * _lightInClouds;
        // Lanterns shine in the clouds too
        var least = stop.IsDark ? 1 : 0;
        _deckProperties.SetColor(SkyColor, Color.Lerp(stop.FromAbove, inClouds + stop.FromAbove * least, cover));
        _deckProperties.SetColor(GroundColor, Color.Lerp(stop.FromBelow, inClouds + stop.FromBelow * least, cover));
        foreach (var part in _deck)
            part.SetPropertyBlock(_deckProperties);
    }

    private void ShowGlow()
    {
        _glowProperties.SetFloat(Lit, _lit);
        foreach (var glow in _glows)
        {
            glow.SetPropertyBlock(_glowProperties);
            glow.enabled = _lit > 0;
        }
    }
}
