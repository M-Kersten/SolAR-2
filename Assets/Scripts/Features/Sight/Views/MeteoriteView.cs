using System.Collections;
using UnityEngine;

/// <summary>
/// A rock of iron that fell from space. It shines in the sun, and that is what the player sees from far away. When they
/// point at it, they see how it came down, long ago.
/// </summary>
public class MeteoriteView : SightView
{
    private const float FallDuration = 1.5f;
    /// <summary>The clip is loudest after 2.2 seconds, and that has to be when it hits the ground.</summary>
    private const float RushStart = 1.13f;
    private const float FlashDuration = .5f;
    private const float FlashSize = 5;
    private const float BallSize = 1.7f;
    // Far away it is still small
    private const float SmallestBall = .35f;
    private const float TailLength = .2f;
    private const float CoolingDuration = 6;
    private const int DustCount = 24;
    private const int RingCount = 26;
    private const int ClodCount = 18;
    private const float BuzzStrength = .8f;
    private const float BuzzDuration = .3f;

    // Now and then the sun is in it. From the middle of the light to its edge, for every metre away
    private const float GlintInterval = 3.2f;
    private const float GlintDuration = .7f;
    private const float GlintSize = .034f;
    // The player who stands next to it sees how it shines
    private const float SmallestGlintDistance = 9;

    private static readonly int Heat = Shader.PropertyToID("_Heat");

    [SerializeField, Tooltip("The middle of the rock")]
    private Transform _middle;

    [SerializeField, Tooltip("Where it comes from, in metres from the middle")]
    private Vector3 _from = new(32, 46, -46);

    [SerializeField, Tooltip("A round light, one metre wide")]
    private Transform _light;

    [SerializeField, Tooltip("The same, for when it falls")]
    private Transform _fire;

    [SerializeField]
    private LineRenderer _tail;

    [SerializeField]
    private ParticleSystem _dust;

    [SerializeField, Tooltip("Flat over the ground, away from where it hits")]
    private ParticleSystem _ring;

    [SerializeField, Tooltip("Pieces of the ground that fly up and come down again")]
    private ParticleSystem _clods;

    [SerializeField]
    private AudioSource _fallSound;

    [SerializeField]
    private AudioSource _hitSound;

    private bool _isShowing;

    protected override void Awake()
    {
        base.Awake();
        HideFire();
    }

    public override IEnumerator Show()
    {
        _isShowing = true;
        _light.gameObject.SetActive(false);
        // It isn't there yet
        RendererOf(0).enabled = false;
        _fallSound.PlayFrom(RushStart);
        _fire.gameObject.SetActive(true);
        _tail.enabled = true;
        for (var time = 0f; time < FallDuration; time += Time.deltaTime)
        {
            var passed = time / FallDuration;
            var size = Mathf.Lerp(SmallestBall, 1, passed) * BallSize;
            ShowLight(_fire, PlaceAt(passed), size);
            _tail.SetPosition(0, PlaceAt(passed));
            _tail.SetPosition(1, PlaceAt(Mathf.Max(0, passed - TailLength)));
            _tail.widthMultiplier = size * .55f;
            yield return null;
        }

        HideFire();
        RendererOf(0).enabled = true;
        _fallSound.Stop();
        _hitSound.Play();
        _dust.Emit(DustCount);
        _ring.Emit(RingCount);
        _clods.Emit(ClodCount);
        PlayerRig.Vibrate(BuzzStrength, BuzzDuration);
        _light.gameObject.SetActive(true);
        for (var time = 0f; time < CoolingDuration; time += Time.deltaTime)
        {
            var flash = Mathf.Clamp01(1 - time / FlashDuration);
            ShowLight(_light, _middle.position, FlashSize * flash * flash);
            SkinOf(0).SetFloat(Heat, 1 - Mathf.SmoothStep(0, 1, time / CoolingDuration));
            yield return null;
        }

        Restore();
    }

    public override void Restore()
    {
        base.Restore();
        _isShowing = false;
        HideFire();
        RendererOf(0).enabled = true;
        _light.gameObject.SetActive(true);
        SkinOf(0).SetFloat(Heat, 0);
    }

    /// <summary>It falls faster and faster, straight to where it lies now.</summary>
    private Vector3 PlaceAt(float passed) => _middle.position + _from * (1 - Mathf.Pow(passed, 1.4f));

    private void HideFire()
    {
        _fire.gameObject.SetActive(false);
        _tail.enabled = false;
    }

    private void ShowLight(Transform spot, Vector3 place, float size)
    {
        spot.SetPositionAndRotation(place, PlayerRig.Camera.transform.rotation);
        spot.localScale = Vector3.one * size;
    }

    protected override void Update()
    {
        base.Update();
        if (_isShowing)
            return;

        var eyes = PlayerRig.Camera.transform.position;
        var distance = Vector3.Distance(eyes, _middle.position);
        var time = Time.time % GlintInterval / GlintDuration;
        var strength = time < 1 && distance > SmallestGlintDistance ? Mathf.Pow(Mathf.Sin(time * Mathf.PI), 3) : 0;
        // In front of the rock, or half of the light is inside
        var place = Vector3.MoveTowards(_middle.position, eyes, 1.3f);
        ShowLight(_light, place, GlintSize * distance * strength);
    }
}
