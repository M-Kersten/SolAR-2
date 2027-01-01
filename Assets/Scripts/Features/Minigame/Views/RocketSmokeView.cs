using UnityEngine;

/// <summary>
/// The smoke of the launch. Before that some of the ice-cold air in the tanks boils away. Then the flame hits a slope under the
/// rocket, that sends most of the smoke to the left through the pit. A part of it comes back up around the platform, first as fire
/// and then as a flood of glowing smoke. That runs up to the hill of the player and splits there: it passes on both sides and below
/// their eyes, never through their face. The rocket leaves a trail behind. Everything is in the metres of the painting.
/// </summary>
[DefaultExecutionOrder(10)]
public class RocketSmokeView : MonoBehaviour
{
    // Speeds are in metres a second. That is also how many metres a cloud flies before it hangs still, because the limit of 0 in
    // the particle system takes away a part of its speed all the time. Drag there takes off the same amount every second, and
    // then fast smoke never stops.

    // For every second
    private const float SteamRate = 9;
    private const float JetRate = 12;
    private const float PitRate = 5.5f;
    private const float PlatformRate = 6.5f;

    // The trail, in metres. High in the sky it is much further away, so there the clouds are larger
    private const float TrailStep = 1.2f;
    private const float TrailSize = 9.5f;
    private const float TrailSpeed = 2.5f;
    private const float TrailWidth = .8f;
    /// <summary>Where the flame ends, under the rocket.</summary>
    private const float TrailBelow = 38;
    private const float TwiceAsLargeAt = 110;

    /// <summary>In metres above the pad. From there the flame doesn't blow into the pit any more.</summary>
    private const float PitUntil = 42;
    private const float PlatformFrom = 1.5f;
    private const float PlatformUntil = 60;
    private const float AroundSpeed = 15;
    private const float TowardPlayerSpeed = 6;

    // Fire that comes up around the tail while the rocket still stands there. In metres above the pad: from there it is gone
    private const float LickRate = 8;
    private const float LicksUntil = 9;

    // The flood. In seconds after the rocket left the ground, for every second, metres and degrees to both sides of straight ahead
    private const float FloodFrom = -2.2f;
    private const float FloodUntil = 6.5f;
    private const float FloodRate = 3.4f;
    /// <summary>In seconds: so long it needs to come all the way.</summary>
    private const float FloodRises = 2.6f;
    private const float FloodStart = .35f;
    private const float FloodClosest = 16;
    private const float FloodFurthest = 24;
    private const float FloodAhead = 12;
    private const float FloodBeside = 118;
    private const float FloodLowest = -6.2f;
    private const float FloodHighest = -4.2f;

    // The cross that is in the sky when the four at its sides fall off. In metres, for every arm
    private const int CrossPuffs = 30;
    private const float CrossSpeed = 84;
    private const float CrossSize = 7;
    private const float CrossMiddleSize = 15;
    /// <summary>What blows out there was flying along with the rocket.</summary>
    private const float FliesAlong = .55f;

    [SerializeField]
    private RocketView _rocket;

    // A color is not a color here: how much it still burns, how much light of the floodlights, how bright, how thick
    [SerializeField, Tooltip("Emits nothing by itself")]
    private ParticleSystem _smoke;

    [SerializeField, Tooltip("From the middle of the painting to the platform")]
    private Vector3 _platform = new(2, -7.45f, 36);

    [SerializeField, Tooltip("Where the smoke comes out under the platform, below that")]
    private float _slopeBelow = 10;

    [SerializeField]
    private AudioSource _steamSound;

    private float _steam;
    private float _jet;
    private float _pit;
    private float _around;
    private float _licks;
    private float _flood;
    private float _trail;
    private bool _hasSplit;

    /// <summary>It still gets new cold air from the ground, and what is too much blows off.</summary>
    public bool IsSteaming { get; set; } = true;

    private void Update()
    {
        var fire = _rocket.FireAt(_rocket.Time);
        if (IsSteaming)
            Emit(ref _steam, SteamRate, Steam);
        _steamSound.volume = Mathf.MoveTowards(_steamSound.volume, IsSteaming ? .5f : 0, Time.deltaTime * .5f);

        if (fire <= 0)
            return;

        var height = _rocket.Rocket.localPosition.y - _rocket.Rest.y;
        var intoPit = fire * Mathf.Clamp01(1.3f - height / PitUntil);
        Emit(ref _jet, JetRate * intoPit, Jet);
        Emit(ref _pit, PitRate * intoPit, Pit);
        if (height < LicksUntil)
            Emit(ref _licks, LickRate * fire * (1 - height / LicksUntil), Lick);
        if (_rocket.Time > FloodFrom && _rocket.Time < FloodUntil)
            Emit(ref _flood, FloodRate, Flood);
        if (height > PlatformFrom && height < PlatformUntil)
            Emit(ref _around, PlatformRate * fire * (1 - height / PlatformUntil), Around);

        if (_rocket.Time > 0)
            _trail += _rocket.Velocity.magnitude * Time.deltaTime;
        var larger = 1 + height / TwiceAsLargeAt;
        while (_trail >= TrailStep * larger)
        {
            _trail -= TrailStep * larger;
            Trail(height, larger, _trail);
        }

        if (!_rocket.HasSides && !_hasSplit)
            Split();
    }

    private static void Emit(ref float waiting, float rate, System.Action one)
    {
        waiting += rate * Time.deltaTime;
        for (; waiting >= 1; waiting--)
            one();
    }

    /// <summary>White wisps that sink along the rocket.</summary>
    private void Steam()
    {
        var side = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward;
        var way = side * Random.Range(.6f, 1.8f) + new Vector3(-1.1f, -1.8f, 0);
        Puff(_rocket.Rest + side * 1.5f + Vector3.up * Random.Range(8f, 21f), way,
            Random.Range(2.6f, 4.8f), Random.Range(2.6f, 4.2f), new Color(0, 1, 1, Random.Range(.18f, .38f)));
    }

    /// <summary>What comes out of the pit is so fast and hot that it is one long tongue of fire and smoke.</summary>
    private void Jet()
    {
        var place = _platform + new Vector3(Random.Range(-3f, 1f), -_slopeBelow + Random.Range(-1f, 1.5f), Random.Range(-4f, 4f));
        var way = new Vector3(-Random.Range(38f, 62f), Random.Range(-1f, 5f), Random.Range(-6f, 6f));
        var data = new Color(.9f, .6f, 1, Random.Range(.6f, .85f));
        Puff(place, way, Random.Range(10f, 16f), Random.Range(1.3f, 2.2f), data);
    }

    /// <summary>And that becomes a bank of smoke, that hangs there while the rocket flies away.</summary>
    private void Pit()
    {
        var place = _platform + new Vector3(Random.Range(-13f, 1f), -_slopeBelow + Random.Range(-1f, 3f), Random.Range(-7f, 7f));
        var way = new Vector3(-Random.Range(22f, 58f), Random.Range(2f, 9f), Random.Range(-9f, 9f));
        var data = new Color(.85f, .55f, Random.Range(.8f, 1.05f), Random.Range(.8f, 1f));
        Puff(place, way, Random.Range(17f, 27f), Random.Range(10f, 15f), data);
    }

    /// <summary>The fire has no room under the platform, so it comes up through the hole as well.</summary>
    private void Lick()
    {
        var side = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward;
        var way = side * Random.Range(1.5f, 4) + Vector3.up * Random.Range(4f, 9f);
        Puff(_platform + side * Random.Range(2.6f, 4.4f) + Vector3.down * Random.Range(.2f, 1.6f), way,
            Random.Range(5f, 8.5f), Random.Range(1.8f, 3), new Color(1, .3f, 1, Random.Range(.7f, .95f)));
    }

    /// <summary>Low over the ground to the player, and past them. The first clouds don't get that far yet.</summary>
    private void Flood()
    {
        var aside = Mathf.Lerp(FloodAhead, FloodBeside, Mathf.Pow(Random.value, 1.3f)) * (Random.value < .5f ? -1 : 1);
        var goal = Quaternion.Euler(0, aside, 0) * Vector3.forward * Random.Range(FloodClosest, FloodFurthest);
        goal.y = Random.Range(FloodLowest, FloodHighest);
        var place = _platform + Vector3.ProjectOnPlane(goal - _platform, Vector3.up).normalized * 6;
        var part = Mathf.Lerp(FloodStart, 1, (_rocket.Time - FloodFrom) / FloodRises);
        Puff(place, (goal - place) * part, Random.Range(8f, 11f), Random.Range(6f, 9f),
            new Color(.45f, .2f, 1, Random.Range(.55f, .8f)));
    }

    /// <summary>Over the platform, away from the hole.</summary>
    private void Around()
    {
        var side = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward;
        // What goes to the player stops halfway, or they would see nothing any more
        var speed = Mathf.Lerp(AroundSpeed, TowardPlayerSpeed, Mathf.InverseLerp(.2f, -.5f, side.z)) * Random.Range(.7f, 1.2f);
        Puff(_platform + side * 4.5f + Vector3.up * 1.2f, side * speed + Vector3.up * Random.Range(.5f, 3f),
            Random.Range(11f, 17f), Random.Range(7f, 10f), new Color(.6f, .8f, 1, Random.Range(.55f, .85f)));
    }

    /// <summary>It starts where the flame ends, and there it still burns a bit.</summary>
    /// <param name="flown">In metres: how far the rocket flew on since this cloud had to come. In one picture it can fly past
    /// more than one of those places.</param>
    private void Trail(float height, float larger, float flown)
    {
        var rocket = _rocket.Rocket;
        var place = rocket.localPosition - _rocket.Velocity.normalized * flown - rocket.localRotation * Vector3.up * TrailBelow;
        if (place.y < _platform.y)
            return;

        place += Random.insideUnitSphere * (TrailWidth * larger);
        var way = Random.insideUnitSphere * (1.1f * larger) - rocket.localRotation * Vector3.up * TrailSpeed;
        var data = new Color(.5f, .5f * Mathf.Clamp01(1 - height / 60), 1, .5f);
        Puff(place, way, TrailSize * Random.Range(.8f, 1.2f) * larger, Random.Range(9f, 13f), data);
    }

    /// <summary>What is left in their tanks blows out, so for a moment there is a white cross in the sky. The flame of the rocket
    /// in the middle lights it, brighter than the lamps on the ground could.</summary>
    private void Split()
    {
        _hasSplit = true;
        var rocket = _rocket.Rocket;
        foreach (var side in _rocket.Sides)
        {
            var way = rocket.localRotation * Vector3.ProjectOnPlane(side.localPosition, Vector3.up).normalized;
            var along = _rocket.Velocity * FliesAlong;
            for (var i = 0; i < CrossPuffs; i++)
            {
                var part = (i + Random.Range(.2f, .8f)) / CrossPuffs;
                // At both ends they are smaller, so there they are closer together
                part -= .06f * Mathf.Sin(part * 2 * Mathf.PI);
                var speed = along + way * (CrossSpeed * Mathf.Lerp(.05f, 1, part)) + Random.insideUnitSphere * 1.5f;
                // Thick halfway, and thin at the end
                var size = Mathf.Lerp(CrossSize, CrossMiddleSize, Mathf.Sin(part * Mathf.PI)) * Random.Range(.8f, 1.2f);
                var data = new Color(.15f, .85f, 1, Mathf.Lerp(.75f, .1f, part * part));
                Puff(rocket.localPosition + way * 2, speed, size, Random.Range(5f, 6.5f), data);
            }
        }
    }

    private void Puff(Vector3 place, Vector3 way, float size, float duration, Color data)
    {
        _smoke.Emit(new ParticleSystem.EmitParams
        {
            position = place,
            velocity = way,
            startSize = size,
            startLifetime = duration,
            rotation = Random.Range(-22f, 22f),
            startColor = data
        }, 1);
    }
}
