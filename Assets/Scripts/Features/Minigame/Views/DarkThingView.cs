using UnityEngine;

/// <summary>
/// Something in the dark part of the crater. It twinkles until the player finds it. For that the light of the mirror has to
/// stay on it for a moment, and a drawn circle around it shows how long that still takes.
/// </summary>
public class DarkThingView : MonoBehaviour
{
    // From the middle of the light to the thing, in degrees. The light ends at 5, so the player always sees what they find
    private const float LitAngle = 4.8f;
    private const float ColdAngle = 7;
    private const float FindDuration = 1.2f;
    /// <summary>The light can slip off it for a moment. Then the player doesn't have to start again.</summary>
    private const float ForgetDuration = 5;
    private const float RingStrength = .85f;
    private const float FadeDuration = .6f;
    private const float RingGrowth = .8f;

    [SerializeField, Tooltip("Where the light can be. More than one for something large")]
    private Transform[] _spots;

    [SerializeField, Tooltip("From the middle to the line of the circle, as the player sees it, in degrees")]
    private float _ringAngle = 3;

    [SerializeField]
    private DrawnRingView _ring;

    [SerializeField, Tooltip("Shines now and then, so the player knows where to look")]
    private GameObject _twinkle;

    [SerializeField, Tooltip("What they say about it")]
    private StoryLine[] _lines;

    /// <summary>From 0 to 1.</summary>
    private float _found;
    /// <summary>From 1 to 0, when the photo has been taken.</summary>
    private float _ringStrength = 1;
    private Vector3 _ringPlace;

    public StoryLine[] Lines => _lines;
    public Transform[] Spots => _spots;
    /// <summary>The light was on it long enough.</summary>
    public bool IsFound => _found >= 1;
    /// <summary>Mariner 10 has a photo of it, so nobody has to look for it any more.</summary>
    public bool IsDone { get; private set; }
    /// <summary>Where the player found it.</summary>
    public Vector3 Place => _ringPlace;
    /// <summary>The light only shows a part of it, and the circle goes around that part.</summary>
    private bool IsLarge => _spots.Length > 1;

    private void Awake()
    {
        _ringPlace = _spots[0].position;
        Twinkle(false);
    }

    public void Twinkle(bool isTwinkling) => _twinkle.SetActive(isTwinkling);

    /// <summary>For every frame in which the player looks for it. Gives back whether they find it right now.</summary>
    /// <param name="isClosest">Nothing else is closer to the light. Only that one gets a circle, so there are never two</param>
    public bool Search(SunMirrorView mirror, bool isClosest)
    {
        if (IsFound)
            return false;

        var isLit = isClosest && mirror.IsShining && AngleTo(mirror) < LitAngle;
        if (isLit)
            _ringPlace = IsLarge ? mirror.LightBeside(NearestSpot(mirror)) : NearestSpot(mirror);
        var change = isLit ? 1 / FindDuration : -1 / (isClosest ? ForgetDuration : FadeDuration);
        _found = Mathf.Clamp01(_found + Time.deltaTime * change);
        return IsFound;
    }

    /// <summary>From 0 to 1: how much of the light is on it.</summary>
    public float LightOf(SunMirrorView mirror)
    {
        return mirror.IsShining ? Mathf.InverseLerp(ColdAngle, LitAngle, AngleTo(mirror)) : 0;
    }

    /// <summary>From the middle of the light, in degrees.</summary>
    public float AngleTo(SunMirrorView mirror) => mirror.AngleTo(NearestSpot(mirror));

    public Vector3 NearestSpot(SunMirrorView mirror)
    {
        var nearest = _spots[0].position;
        foreach (var spot in _spots)
            if (mirror.AngleTo(spot.position) < mirror.AngleTo(nearest))
                nearest = spot.position;
        return nearest;
    }

    /// <summary>Mariner 10 takes a photo of it.</summary>
    public void Finish()
    {
        IsDone = true;
        Twinkle(false);
    }

    private void LateUpdate()
    {
        if (IsDone)
            _ringStrength = Mathf.MoveTowards(_ringStrength, 0, Time.deltaTime / FadeDuration);
        if (_found <= 0 || _ringStrength <= 0)
        {
            _ring.Hide();
            return;
        }

        _ring.Show(_ringPlace, _ringAngle + RingGrowth * (1 - _ringStrength), RingStrength * _ringStrength, Mathf.SmoothStep(0, 1, _found));
    }
}
