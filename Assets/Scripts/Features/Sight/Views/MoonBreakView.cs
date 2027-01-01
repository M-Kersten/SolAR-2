using UnityEngine;

/// <summary>
/// The last day of Triton, as something that runs forwards and backwards: how big Neptune is in the sky, how the ground trembles and falls apart, and how a ring
/// grows out of the pieces. It only shows a moment. What happens when is up to LastDayView.
/// </summary>
public class MoonBreakView : MonoBehaviour
{
    // How wide Neptune is in the sky, and how high its middle stands, for every time that the player pulled it closer. In degrees
    private static readonly float[] Widths = { 8, 14, 26, 50 };
    private static readonly float[] Heights = { 25, 24, 21, 15 };
    /// <summary>As far away as the ring needs it to be, in metres.</summary>
    private const float Distance = 900;

    // The button in front of it, in metres and degrees
    private const float ButtonDistance = 8;
    private const float Easier = 5;

    private static readonly int Broken = Shader.PropertyToID("_Broken");
    private static readonly int Shake = Shader.PropertyToID("_Shake");
    private static readonly int Gaps = Shader.PropertyToID("_Gaps");
    private static readonly int Near = Shader.PropertyToID("_Near");
    private static readonly int Grown = Shader.PropertyToID("_Grown");
    private static readonly int Shadow = Shader.PropertyToID("_Shadow");

    [SerializeField, Tooltip("The ground in pieces, and what stands on it")]
    private Renderer[] _pieces;

    [SerializeField, Tooltip("A ball with a radius of 1")]
    private Renderer _planet;

    [SerializeField]
    private Renderer _ring;

    [SerializeField, Tooltip("What the player points at. It stays in front of the planet, and is as wide")]
    private Transform _button;

    private MaterialPropertyBlock _look;
    private float _pulls;
    private float _broken;

    /// <summary>How often Neptune was pulled closer. Also in between.</summary>
    public float Pulls
    {
        get => _pulls;
        set
        {
            _pulls = Mathf.Clamp(value, 0, Widths.Length - 1);
            PlacePlanet();
        }
    }

    /// <summary>In seconds. 0 is still whole.</summary>
    public float SecondsBroken
    {
        get => _broken;
        set => _broken = Mathf.Max(0, value);
    }

    /// <summary>From 0 to 1.</summary>
    public float Trembling { get; set; }

    /// <summary>From 0 to 1: how far the gaps in the ground are open.</summary>
    public float Cracked { get; set; }

    /// <summary>From 0 to 1.</summary>
    public float RingGrown { get; set; }

    /// <summary>From the eyes of the player, in the world.</summary>
    public Vector3 ToPlanet => _planet.transform.position - transform.position;

    public Transform Planet => _planet.transform;

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        PlacePlanet();
    }

    private void LateUpdate()
    {
        _look.Clear();
        _look.SetFloat(Broken, _broken);
        _look.SetFloat(Shake, Trembling);
        _look.SetFloat(Gaps, Cracked);
        _look.SetFloat(Near, Mathf.Pow(_pulls / (Widths.Length - 1), 2));
        foreach (var piece in _pieces)
            piece.SetPropertyBlock(_look);

        _ring.enabled = RingGrown > 0;
        _look.Clear();
        _look.SetFloat(Grown, RingGrown);
        _ring.SetPropertyBlock(_look);
        // The planet has a material of its own for the hand that points at it
        _planet.material.SetFloat(Shadow, Mathf.InverseLerp(.4f, 1, RingGrown));
    }

    private void PlacePlanet()
    {
        var before = Mathf.Min((int)_pulls, Widths.Length - 2);
        var part = _pulls - before;
        // Twice as wide feels like the same step everywhere
        var width = Widths[before] * Mathf.Pow(Widths[before + 1] / Widths[before], part);
        var way = Quaternion.Euler(-Mathf.Lerp(Heights[before], Heights[before + 1], part), 0, 0) * Vector3.forward;
        var planet = _planet.transform;
        planet.localPosition = way * Distance;
        planet.localScale = Vector3.one * (Distance * Mathf.Sin(width / 2 * Mathf.Deg2Rad));

        _button.localPosition = way * ButtonDistance;
        _button.localScale = Vector3.one * (2 * ButtonDistance * Mathf.Sin((width / 2 + Easier) * Mathf.Deg2Rad));
    }
}
