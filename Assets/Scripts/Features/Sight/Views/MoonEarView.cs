using System.Collections;
using UnityEngine;

/// <summary>
/// An instrument that feels how the ground shakes. A stone from space hits the plain, without a trail of fire and without a
/// sound. The shaking runs through the ground: dust hops up, the instrument trembles, and then the player feels it too. The
/// Moon has hardly any water in it, so it keeps shaking for a long time.
/// </summary>
public class MoonEarView : MonoBehaviour
{
    /// <summary>In metres per second, every second.</summary>
    private const float MoonGravity = 1.62f;

    // The stone. A real one is much too fast to see
    private const float LookTime = .5f;
    private const float FallDuration = 1.3f;
    private const float StoneTurns = 300;
    private const float FlashDuration = .45f;
    private const float FlashSize = 4;

    // What it throws up. Without air every grain draws a clean curve, and none of them stays up
    private const int GrainCount = 620;
    private const float SlowestGrain = 1.6f;
    private const float FastestGrain = 4.1f;
    private const float LowestAngle = 44;
    private const float HighestAngle = 62;
    /// <summary>Slow dust stays together, and hides the crater until it is there.</summary>
    private const int CloudCount = 40;
    private const float CloudSpeed = .4f;
    private const float CloudSize = 1.1f;

    // The crater
    /// <summary>The dust that it throws out lies as far as this from the middle, for a crater of one metre.</summary>
    private const float CraterReach = 3;
    private const float CraterDuration = .5f;

    // The shaking. It runs slowly enough to see it come
    private const float WaveSpeed = 4.2f;
    private const float WaveAngle = 34;
    private const float WaveWidth = .35f;
    private const float WaveGrains = 260;
    private const float ShakeDuration = 15;
    private const float ShakeFade = 5.5f;
    private const float ShakeGrains = 520;
    private const float NearestGrain = 1.7f;
    private const float FurthestGrain = 4.5f;
    private const float FastestHop = .95f;
    /// <summary>In degrees.</summary>
    private const float Tremble = 1.3f;
    private const float BuzzStrength = .5f;
    private const float BuzzInterval = .16f;

    private static readonly int[] Craters =
    {
        Shader.PropertyToID("_First"), Shader.PropertyToID("_Second"), Shader.PropertyToID("_Third")
    };

    [SerializeField, Tooltip("Its shape starts at the eyes of the painter, like everything that is painted")]
    private Transform _ear;

    [SerializeField, Tooltip("In the middle of its feet")]
    private Transform _foot;

    [SerializeField]
    private Transform _stone;

    [SerializeField, Tooltip("Where the stone comes from, in metres from where it hits")]
    private Vector3 _from = new(-7, 15, 9);

    [SerializeField, Tooltip("A round light, one metre wide")]
    private Transform _flash;

    [SerializeField, Tooltip("What the stone throws up")]
    private ParticleSystem _grains;

    [SerializeField, Tooltip("Dust that hops where the ground shakes")]
    private ParticleSystem _hops;

    [SerializeField, Tooltip("The ground with the craters in it, over the ground without them")]
    private Renderer _craters;

    [SerializeField, Tooltip("Where a stone hits, one after the other. The scale is the size of the crater")]
    private Transform[] _spots;

    [Header("Height of the ground (metres, from the eyes of the painter)")]
    [SerializeField, Tooltip("The first corner, in X and Z")]
    private Vector2 _groundCorner;

    [SerializeField]
    private int _groundColumns;

    [SerializeField, Tooltip("One for every metre, row by row")]
    private float[] _groundHeights = { };

    private PlayerRig _playerRig;
    private Material _craterSkin;
    private Coroutine _quake;
    private int _next;

    /// <summary>The player feels it.</summary>
    public bool IsShaking { get; private set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _craterSkin = _craters.material;
        Restore();
    }

    private void OnDestroy() => Destroy(_craterSkin);

    /// <summary>Until it hits. The shaking goes on by itself.</summary>
    public IEnumerator DropStone()
    {
        Calm();
        yield return new WaitForSeconds(LookTime);

        var spot = _next;
        _next = (_next + 1) % _spots.Length;
        var goal = _spots[spot].localPosition;
        _stone.gameObject.SetActive(true);
        for (var time = 0f; time < FallDuration; time += Time.deltaTime)
        {
            _stone.localPosition = goal + _from * (1 - time / FallDuration);
            _stone.localRotation = Quaternion.AngleAxis(time * StoneTurns, new Vector3(.6f, .3f, .74f));
            yield return null;
        }

        _stone.gameObject.SetActive(false);
        _quake = StartCoroutine(Quake(spot));
    }

    /// <summary>As if no stone ever fell here.</summary>
    public void Restore()
    {
        Calm();
        _stone.gameObject.SetActive(false);
        _grains.Clear();
        _hops.Clear();
        _craters.enabled = false;
        foreach (var crater in Craters)
            _craterSkin.SetVector(crater, Vector4.zero);
        _next = 0;
    }

    private void Calm()
    {
        if (_quake != null)
            StopCoroutine(_quake);

        _quake = null;
        IsShaking = false;
        _flash.gameObject.SetActive(false);
        PlaceEar(Quaternion.identity);
    }

    private IEnumerator Quake(int spot)
    {
        var middle = _spots[spot].localPosition;
        var size = _spots[spot].localScale.x;
        ThrowGrains(middle, size);
        _craters.enabled = true;
        _flash.gameObject.SetActive(true);

        // The player stands at the origin
        var toPlayer = -new Vector2(middle.x, middle.z);
        var distance = toPlayer.magnitude;
        var earDistance = Vector3.Distance(middle, _foot.localPosition);
        var duration = distance / WaveSpeed + ShakeDuration;
        // A crater that is there already stays as it is
        var isNew = _craterSkin.GetVector(Craters[spot]).w <= 0;
        var (waveGrains, shakeGrains, nextBuzz) = (0f, 0f, 0f);
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            ShowFlash(middle, 1 - time / FlashDuration);
            if (isNew)
                ShowCrater(spot, middle, size * CraterReach * Mathf.SmoothStep(0, 1, time / CraterDuration));

            var radius = time * WaveSpeed;
            if (radius < distance)
            {
                for (waveGrains += WaveGrains * Time.deltaTime; waveGrains >= 1; waveGrains--)
                    HopInWave(middle, toPlayer / distance, radius);
            }

            PlaceEar(TrembleAt(time - earDistance / WaveSpeed));
            var felt = time - distance / WaveSpeed;
            IsShaking = felt > 0;
            if (IsShaking)
            {
                var strength = Mathf.Exp(-felt / ShakeFade);
                for (shakeGrains += ShakeGrains * strength * Time.deltaTime; shakeGrains >= 1; shakeGrains--)
                    HopAroundPlayer(strength);
                if (felt >= nextBuzz)
                {
                    _playerRig.Vibrate(BuzzStrength * strength, BuzzInterval);
                    nextBuzz += BuzzInterval;
                }
            }

            yield return null;
        }

        Calm();
    }

    private void ShowFlash(Vector3 middle, float left)
    {
        _flash.gameObject.SetActive(left > 0);
        if (left <= 0)
            return;

        _flash.localPosition = middle;
        _flash.rotation = _playerRig.Camera.transform.rotation;
        _flash.localScale = Vector3.one * (FlashSize * left * left);
    }

    private void ShowCrater(int spot, Vector3 middle, float reach) =>
        _craterSkin.SetVector(Craters[spot], new Vector4(middle.x, middle.y, middle.z, Mathf.Max(reach, .001f)));

    /// <summary>They leave together as an open cone, and come down in a ring that grows.</summary>
    private void ThrowGrains(Vector3 middle, float size)
    {
        for (var i = 0; i < GrainCount; i++)
        {
            var isCloud = i < CloudCount;
            var speed = Mathf.Lerp(SlowestGrain, FastestGrain, Mathf.Pow(Random.value, 1.5f)) * Mathf.Sqrt(size) * (isCloud ? CloudSpeed : 1);
            var angle = Random.Range(LowestAngle, HighestAngle);
            var up = Mathf.Sin(angle * Mathf.Deg2Rad) * speed;
            var direction = Quaternion.Euler(0, Random.value * 360, 0) * Vector3.forward;
            var grain = new ParticleSystem.EmitParams
            {
                position = middle + direction * (Random.value * .4f * size),
                velocity = direction * (Mathf.Cos(angle * Mathf.Deg2Rad) * speed) + Vector3.up * up,
                startLifetime = 2 * up / MoonGravity
            };
            if (isCloud)
                grain.startSize = CloudSize * size * Random.Range(.6f, 1);
            _grains.Emit(grain, 1);
        }
    }

    private void HopInWave(Vector3 middle, Vector2 ahead, float radius)
    {
        var direction = Quaternion.Euler(0, 0, Random.Range(-WaveAngle, WaveAngle)) * ahead;
        var place = new Vector2(middle.x, middle.z) + (Vector2)direction * (radius + Random.Range(-WaveWidth, WaveWidth));
        // Not through the deck
        if (place.magnitude > NearestGrain)
            Hop(place, 1);
    }

    private void HopAroundPlayer(float strength)
    {
        var angle = Random.value * Mathf.PI * 2;
        var place = new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)) * Random.Range(NearestGrain, FurthestGrain);
        Hop(place, Mathf.Sqrt(strength));
    }

    private void Hop(Vector2 place, float strength)
    {
        var up = FastestHop * Random.Range(.6f, 1) * strength;
        _hops.Emit(new ParticleSystem.EmitParams
        {
            position = new Vector3(place.x, GroundAt(place), place.y),
            velocity = Vector3.up * up,
            // Far away a small one would not be seen
            startSize = Random.Range(.022f, .05f) + .009f * place.magnitude,
            startLifetime = 2 * up / MoonGravity
        }, 1);
    }

    private float GroundAt(Vector2 place)
    {
        var rows = _groundHeights.Length / _groundColumns;
        var column = Mathf.Clamp(place.x - _groundCorner.x, 0, _groundColumns - 1.001f);
        var row = Mathf.Clamp(place.y - _groundCorner.y, 0, rows - 1.001f);
        var first = (int)row * _groundColumns + (int)column;
        var (across, along) = (column % 1, row % 1);
        var near = Mathf.Lerp(_groundHeights[first], _groundHeights[first + 1], across);
        var far = Mathf.Lerp(_groundHeights[first + _groundColumns], _groundHeights[first + _groundColumns + 1], across);
        return Mathf.Lerp(near, far, along);
    }

    private static Quaternion TrembleAt(float time)
    {
        if (time < 0)
            return Quaternion.identity;

        var strength = Tremble * Mathf.Exp(-time / ShakeFade) * Mathf.Clamp01(time * 4);
        return Quaternion.Euler(Mathf.Sin(time * 47) * strength, Mathf.Sin(time * 31) * strength * .5f, Mathf.Sin(time * 39 + 1) * strength);
    }

    /// <summary>Around its foot, although its shape starts somewhere else.</summary>
    private void PlaceEar(Quaternion turn)
    {
        var foot = _foot.localPosition;
        _ear.SetLocalPositionAndRotation(foot - turn * foot, turn);
    }
}
