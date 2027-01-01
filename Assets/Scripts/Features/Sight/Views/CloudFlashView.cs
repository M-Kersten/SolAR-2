using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// Lightning inside the clouds around the deck. For a moment light shines through them, and it is on everything on the deck too. The thunder comes later,
/// from the same side.
/// </summary>
[RequireComponent(typeof(MeshRenderer))]
public class CloudFlashView : MonoBehaviour
{
    /// <summary>In seconds. The light goes to and fro between the clouds, so it lingers.</summary>
    private const float FadeTime = .17f;
    /// <summary>In metres.</summary>
    private const float ThunderAway = 7;

    private static readonly int WayProperty = Shader.PropertyToID("_Way");
    private static readonly int ReachProperty = Shader.PropertyToID("_Reach");
    private static readonly int StrengthProperty = Shader.PropertyToID("_Strength");
    private static readonly int TravelledProperty = Shader.PropertyToID("_Travelled");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField]
    private AudioSource _thunder;

    [SerializeField, Tooltip("Only when the deck sails through these clouds")]
    private CloudBankView _clouds;

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _properties;
    private float _loudness;

    /// <summary>The next one has to wait. More than two flashes in a second can make some people ill.</summary>
    public bool IsStriking { get; private set; }

    /// <summary>Where the last one was.</summary>
    public Transform Thunder => _thunder.transform;

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = false;
        _properties = new MaterialPropertyBlock();
        _loudness = _thunder.volume;
    }

    private void OnDisable()
    {
        if (IsStriking)
            Shader.SetGlobalVector(PassingLight, Vector4.zero);
        IsStriking = _renderer.enabled = false;
    }

    /// <param name="turn">In degrees, to the right. For a strike that has to be somewhere as the player sees it</param>
    public void Strike(CloudStrike strike, float turn = 0)
    {
        if (!IsStriking && isActiveAndEnabled)
            StartCoroutine(Flicker(strike, turn));
    }

    private IEnumerator Flicker(CloudStrike strike, float turn)
    {
        IsStriking = true;
        var way = Quaternion.Euler(-strike.Pitch, strike.Yaw + turn, 0) * Vector3.forward;
        _thunder.transform.localPosition = way * ThunderAway;
        _thunder.clip = strike.Thunder;
        _thunder.volume = _loudness * strike.Loudness;
        _thunder.pitch = UnityEngine.Random.Range(.88f, 1.04f);
        _thunder.PlayDelayed(strike.ThunderDelay);

        _properties.SetVector(WayProperty, way);
        _properties.SetVector(ReachProperty, new Vector4(strike.Size.x, strike.Size.y, strike.Bolt));
        _renderer.enabled = true;
        for (var time = 0f; time < LightningFlash.Duration; time += Time.deltaTime)
        {
            var strength = LightningFlash.Strength(time, FadeTime);
            _properties.SetFloat(StrengthProperty, strength);
            if (_clouds != null)
                _properties.SetVector(TravelledProperty, _clouds.Travelled);
            _renderer.SetPropertyBlock(_properties);
            Shader.SetGlobalVector(PassingLight, strike.Shine * strength);
            yield return null;
        }

        _renderer.enabled = false;
        Shader.SetGlobalVector(PassingLight, Vector4.zero);
        yield return LightningFlash.Pause(1);
        IsStriking = false;
    }
}

/// <summary>Where lightning strikes in the clouds, and how that looks and sounds.</summary>
[Serializable]
public struct CloudStrike
{
    [Tooltip("In degrees: 0 = straight ahead, 90 = right")]
    public float Yaw;
    [Tooltip("In degrees: 0 = level, 90 = straight up")]
    public float Pitch;
    [Tooltip("From the middle to the edge, sideways and up. In degrees")]
    public Vector2 Size;
    [Range(0, 1), Tooltip("How clear the bolt itself is. 0 = only its light")]
    public float Bolt;
    [Tooltip("Light on the deck, the robot and the clouds that the deck sails through. More when it is close")]
    public Vector4 Shine;
    public AudioClip Thunder;
    [Range(0, 1)]
    public float Loudness;
    [Tooltip("In seconds. Sound is slower than light, so far away it takes longer")]
    public float ThunderDelay;
}
