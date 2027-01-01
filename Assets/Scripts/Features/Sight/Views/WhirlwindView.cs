using System.Collections;
using UnityEngine;

/// <summary>
/// A dust devil that dances around in the crater. When the player points at it, it comes to them and goes right over them.
/// They hardly feel it, because the air on Mars is so thin.
/// </summary>
public class WhirlwindView : SightView
{
    // How it wanders, in metres and in radians per second. The two don't fit, so it is never twice the same
    private const float WanderAside = 6;
    private const float WanderAhead = 4;
    private const float AsideSpeed = .13f;
    private const float AheadSpeed = .09f;

    // It takes its time when it is around the player
    private const float ComingSpeed = 3.6f;
    private const float PassingSpeed = 1.1f;
    private const float GoesOnFor = 15;
    private const float FadeDistance = 9;
    private const float GrowDuration = 3;

    // From the middle of it to the player, in metres
    private const float Outside = 7;
    private const float Inside = 1.2f;
    private const float DustPerSecond = 60;
    // Most of the dust is sand: small, but the player sees each grain. The rest are big soft clouds
    private const float CloudShare = .25f;
    private const float SmallestGrain = .03f;
    private const float BiggestGrain = .09f;
    private const float SmallestCloud = 1.2f;
    private const float BiggestCloud = 2.2f;
    // Around the eyes of the player, in metres
    private const float NearestDust = 1.1f;
    private const float FurthestDust = 3;
    private const float LowestDust = -1.4f;
    private const float HighestDust = 1.2f;
    private const float SwirlSpeed = 2.6f;
    private const float RiseSpeed = .5f;
    private const float BuzzStrength = .35f;
    private const float BuzzInterval = .12f;

    /// <summary>When the player is in the middle of it.</summary>
    private const float LoudestWind = .6f;

    /// <summary>The pointer ends a bit further.</summary>
    private const float Reach = 7.5f;
    private const float MiddleHeight = 3.2f;
    /// <summary>Of its shape, in metres.</summary>
    private const float Height = 17;

    // Its shadow on the ground. Further away than this nobody sees it, and then the ground does not have to look for it
    private const float Shade = .5f;
    private const float ShadeFrom = 55;
    private const float ShadeTo = 40;

    private static readonly int DevilShade = Shader.PropertyToID("_DevilShade");

    // Lighter than the ground, or the player doesn't see them
    private static readonly Color GrainColor = new(1, .84f, .64f);
    private static readonly Color CloudColor = new(.66f, .42f, .26f, .6f);

    [SerializeField, Tooltip("Its foot is at the origin")]
    private Transform _devil;

    [SerializeField, Tooltip("It goes along, so the player can point at it from everywhere")]
    private Transform _landmark;

    [SerializeField, Tooltip("The dust around the player. It gets its place and size from here")]
    private ParticleSystem _haze;

    [SerializeField, Tooltip("A loop. Goes along with it")]
    private AudioSource _wind;

    private Vector3 _home;
    private Vector3 _size;
    private float _quiet;
    private float _dustToCome;
    /// <summary>From 0, when a new one starts, to 1.</summary>
    private float _grown = 1;
    private float _buzzAt;
    private bool _isComing;

    protected override void Awake()
    {
        base.Awake();
        _home = _devil.position;
        _size = _devil.localScale;
        _quiet = _wind.volume;
        Wander();
    }

    private void OnDisable() => Shader.SetGlobalVector(DevilShade, Vector4.zero);

    public override IEnumerator Show()
    {
        _isComing = true;
        var start = _devil.position;
        var way = Vector3.ProjectOnPlane(PlayerRig.Camera.transform.position - start, Vector3.up);
        var ahead = way.normalized;
        var length = way.magnitude + GoesOnFor;
        var speed = ComingSpeed;
        for (var walked = 0f; walked < length; walked += speed * Time.deltaTime)
        {
            StandAt(start + ahead * walked, Mathf.Clamp01((length - walked) / FadeDistance));
            var nearby = Nearby();
            Blow(nearby);
            speed = Mathf.Lerp(ComingSpeed, PassingSpeed, nearby);
            yield return null;
        }

        // A new one grows where this one came from
        _wind.volume = _quiet;
        _isComing = false;
        _grown = 0;
    }

    public override void Restore()
    {
        base.Restore();
        _isComing = false;
        _grown = 1;
        _wind.volume = _quiet;
        _haze.Clear();
        Wander();
    }

    /// <summary>1 when the player is in the middle of it, and 0 when they don't notice it yet.</summary>
    private float Nearby()
    {
        var way = Vector3.ProjectOnPlane(PlayerRig.Camera.transform.position - _devil.position, Vector3.up);
        return Mathf.InverseLerp(Outside, Inside, way.magnitude);
    }

    /// <summary>What the player notices of it: dust, wind, and a soft buzz in their hands.</summary>
    private void Blow(float nearby)
    {
        _wind.volume = Mathf.Lerp(_quiet, LoudestWind, nearby);
        if (nearby <= 0)
            return;

        _dustToCome += DustPerSecond * nearby * Time.deltaTime;
        while (_dustToCome >= 1)
        {
            _dustToCome--;
            Swirl();
        }

        if (Time.time < _buzzAt)
            return;

        _buzzAt = Time.time + BuzzInterval;
        PlayerRig.Vibrate(BuzzStrength * nearby, BuzzInterval);
    }

    /// <summary>One more grain of sand or cloud of dust, that flies around the player.</summary>
    private void Swirl()
    {
        var outwards = Quaternion.AngleAxis(Random.Range(0, 360f), Vector3.up) * Vector3.forward;
        var isCloud = Random.value < CloudShare;
        _haze.Emit(new ParticleSystem.EmitParams
        {
            position = PlayerRig.Camera.transform.position + outwards * Random.Range(NearestDust, FurthestDust)
                + Vector3.up * Random.Range(LowestDust, HighestDust),
            velocity = Vector3.Cross(Vector3.up, outwards) * SwirlSpeed + Vector3.up * RiseSpeed,
            startSize = isCloud ? Random.Range(SmallestCloud, BiggestCloud) : Random.Range(SmallestGrain, BiggestGrain),
            startColor = isCloud ? CloudColor : GrainColor
        }, 1);
    }

    private void Wander() => StandAt(WanderPlace(), Mathf.SmoothStep(0, 1, _grown));

    private Vector3 WanderPlace()
    {
        return _home + new Vector3(Mathf.Sin(Time.time * AsideSpeed) * WanderAside, 0, Mathf.Sin(Time.time * AheadSpeed) * WanderAhead);
    }

    private void StandAt(Vector3 place, float grown)
    {
        place.y = Surface.GroundAt(place);
        _devil.position = place;
        _devil.localScale = _size * grown;
        _landmark.position = place + Vector3.up * MiddleHeight;

        var away = Vector3.Distance(place, PlayerRig.Camera.transform.position);
        var shade = Shade * grown * Mathf.InverseLerp(ShadeFrom, ShadeTo, away);
        Shader.SetGlobalVector(DevilShade, new Vector4(place.x, place.z, _size.y * Height, shade));
    }

    protected override void Update()
    {
        base.Update();
        if (!_isComing)
        {
            _grown = Mathf.MoveTowards(_grown, 1, Time.deltaTime / GrowDuration);
            Wander();
        }

        var eyes = PlayerRig.Camera.transform.position;
        ButtonOf(0).transform.position = Vector3.MoveTowards(eyes, _landmark.position, Reach);
    }
}
