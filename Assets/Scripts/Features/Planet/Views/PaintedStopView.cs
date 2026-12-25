using UnityEngine;

/// <summary>
/// One of the places that a lookout deck sails to: a painting all around the player, and everything that belongs to it.
/// The deck itself is not in it, because the player stays on that.
/// </summary>
public class PaintedStopView : MonoBehaviour
{
    private const float FlyingDistance = 5.5f;
    // The ball of clouds around the deck is 3.3 m
    private const float FlyingHeight = 3.2f;
    private const float LastClouds = .12f;

    [Tooltip("The shapes with the painting on them. Their origin is the point that it was painted from")]
    public Transform Painting;

    [Tooltip("The part of the painting that is too far away to need a shape")]
    public Material Sky;

    [Tooltip("How high the eyes of the painter were above the painted ground, in metres. 0 when there is no ground")]
    public float PainterHeight;

    [Tooltip("How far the painted ground is below the floor of the deck, in metres")]
    public float GroundBelowDeck;

    [Tooltip("What there is to see, as a landmark. It has the words that the robot says here")]
    public LandmarkView Sight;

    [Tooltip("The sun or the moon")]
    public Light Light;

    [Header("Light on the deck from the sky and the clouds")]
    public Color FromAbove = Color.grey;
    public Color FromBelow = Color.grey;

    [Tooltip("The lanterns on the deck are lit")]
    public bool IsDark;

    [Tooltip("Light on the signs from below. The sun does it by day, the lanterns by night")]
    public Vector3 Shine;

    [Header("The clouds that the deck sails through")]
    public Color LightClouds = Color.white;
    public Color DarkClouds = Color.grey;

    [SerializeField, Tooltip("Somebody next to the deck. They fly off when it leaves, or they would stick out of the clouds")]
    private Transform _neighbor;

    [Header("When the deck comes down on the ground")]
    [SerializeField, Tooltip("The painted ground and what stands on it. Empty when there is no ground")]
    private Transform _land;

    [SerializeField]
    private AudioSource _touchdown;

    private Vector3 _neighborPlace;
    private bool _isFlying;
    private float _brightness;

    /// <summary>How thick the clouds are that the deck sails through: 0 = nothing, 1 = nothing else to see.</summary>
    public float Clouds { get; private set; }

    /// <summary>The strength of the sun or the moon, without clouds in front of it.</summary>
    public float Brightness
    {
        get => _brightness;
        set
        {
            _brightness = value;
            ShowLight();
        }
    }

    /// <summary>Everything that the player can travel to from here, and the sight itself.</summary>
    public LandmarkView[] Landmarks => GetComponentsInChildren<LandmarkView>(true);

    private void Awake()
    {
        _brightness = Light.intensity;
        if (_neighbor != null)
            _neighborPlace = _neighbor.localPosition;
    }

    /// <summary>In thick clouds (1) there are no sunbeams, and a neighbor is out of sight.</summary>
    public void Hide(float clouds)
    {
        Clouds = clouds;
        ShowLight();
        if (_land != null)
            Lift(clouds);
        if (_neighbor == null)
            return;

        // Away early and back late, so that no wing sticks out of the clouds
        var away = 1 - (1 - clouds) * (1 - clouds);
        _neighbor.localPosition = _neighborPlace + _neighborPlace.normalized * (FlyingDistance * away);
    }

    /// <summary>In thick clouds the deck is so high that the ground is below them too. It lands just before the last ones are gone.</summary>
    private void Lift(float clouds)
    {
        var height = FlyingHeight * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(LastClouds, 1, clouds));
        _land.localPosition = Vector3.down * height;
        if (_isFlying && height <= 0)
            _touchdown.Play();
        _isFlying = height > 0;
    }

    // Never quite off: without a sun, the signs would get the light that they have in space
    private void ShowLight() => Light.intensity = _brightness * Mathf.Lerp(1, .02f, Clouds);
}
