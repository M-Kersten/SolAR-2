using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// Gale crater on Mars: real land, so the player can travel through it. Only around the player it is sharp. It can show how
/// it was more than three billion years ago, with a river and a lake, and how blue an evening on Mars is.
/// </summary>
[RequireComponent(typeof(PlanetSurfaceView))]
public class CraterView : MonoBehaviour
{
    private const float RiverDuration = 7;
    // Along the river, in metres: where the water starts to come, and how far it goes on
    private const float RiverBehind = 34;
    private const float RiverAhead = 46;
    private const float Dry = -99;
    private const float Everywhere = 999;

    private const float LakeDuration = 9.5f;
    private const float LowestLake = -3.7f;
    private const float NoLake = -9;
    private const float RiverBeforeLake = 30;
    private const float RiverInLake = 9;
    private const float DuskStart = .15f;

    // How much air there is in between, per metre: everywhere, and extra in the thin haze that lies on the ground. On a clear day it is less,
    // but then a rock on a kilometre looks as close as one on a hundred metres
    private const float AirEverywhere = 1 / 5000f;
    private const float HazeOnGround = 1 / 420f;
    // How high that haze lies, and the ground that it lies on, in metres. From a high place you look down on more of it
    private const float HazeHeight = 6;
    private const float HazeHeightFromAbove = 8.5f;
    private const float HazeFloor = -2;
    private const float HighPlace = 10;

    private const float WaterVolume = .2f;
    private const float WaterFade = 1.2f;

    private static readonly int Evening = Shader.PropertyToID("_Evening");
    private static readonly int Air = Shader.PropertyToID("_Air");
    private static readonly int AirColor = Shader.PropertyToID("_AirColor");
    private static readonly int AirToSun = Shader.PropertyToID("_AirToSun");
    // Measured in the two pictures of the sky, right above the horizon
    private static readonly Vector4 DayAir = new(.495f, .257f, .134f);
    private static readonly Vector4 DayAirToSun = new(.535f, .567f, .613f);
    private static readonly Vector4 EveningAir = new(.221f, .118f, .081f);
    private static readonly Vector4 EveningAirToSun = new(.470f, .645f, .785f);

    private static readonly int RiverFront = Shader.PropertyToID("_RiverFront");
    private static readonly int LakeLevel = Shader.PropertyToID("_LakeLevel");
    private static readonly int StonesInWater = Shader.PropertyToID("_StonesInWater");

    [SerializeField]
    private Material _sky;

    [SerializeField]
    private Light _sun;

    [SerializeField, Tooltip("Where the Sun goes in the evening, and which color it has then")]
    private Light _eveningSun;

    [SerializeField]
    private Renderer _river;

    [SerializeField, Tooltip("Where the river starts to be, along its own line in metres")]
    private float _riverStart = 95;

    [SerializeField]
    private Renderer _lake;

    [SerializeField, Tooltip("World height of the lake when it is full")]
    private float _fullLake;

    [SerializeField, Tooltip("A loop. It goes along with the player")]
    private AudioSource _waterSound;

    [SerializeField, Tooltip("For when the water comes")]
    private AudioSource _rushSound;

    private readonly Vector4[] _stones = new Vector4[3];
    private PlanetModel _planetModel;
    private PlanetSurfaceView _surface;
    private PlayerRig _playerRig;
    private PlaceLightView _around;
    private CraterStop[] _stops;
    private CraterStop _here;
    private Coroutine _water;
    private float _dayIntensity;
    private Color _dayColor;
    private Quaternion _dayTurn;
    private float _front;
    private float _volume;

    /// <summary>Of all places where the player can stand, also when they can't go there yet.</summary>
    public IEnumerable<LandmarkView> Landmarks => _stops.Select(stop => stop.Landmark);
    /// <summary>It is evening once the lake is full, and it stays evening.</summary>
    public bool IsEvening { get; private set; }

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _surface = GetComponent<PlanetSurfaceView>();
        _stops = GetComponentsInChildren<CraterStop>(true);
        _dayIntensity = _sun.intensity;
        _dayColor = _sun.color;
        _dayTurn = _sun.transform.rotation;
        _eveningSun.enabled = false;
        RenderSettings.skybox = _sky;
        _around = GetComponentInChildren<PlaceLightView>();
        ShowEvening(0);

        // Before OnLanded, because then the signs look for a place
        _planetModel.OnSpawnedOnPlanet += FaceStop;
        _playerRig.OnRecentered += _surface.Land;
        StandAt(_stops[0]);
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= FaceStop;
        _playerRig.OnRecentered -= _surface.Land;
        Shader.SetGlobalFloat(Evening, 0);
        Shader.SetGlobalVector(Air, Vector4.zero);
    }

    /// <summary>The land gets sharp around this stop. Only while the player can't see it.</summary>
    public void StandAt(CraterStop stop)
    {
        _here = stop;
        foreach (var other in _stops)
            other.ShowDetails(other == stop);

        var isHigh = stop.transform.position.y > HighPlace;
        Shader.SetGlobalVector(Air, new Vector4(AirEverywhere, HazeOnGround, isHigh ? HazeHeightFromAbove : HazeHeight, HazeFloor));

        // After a recenter the player lands here again, and not where they came from
        _surface.SpawnPosition.position = stop.transform.position;
        for (var i = 0; i < _stones.Length; i++)
            _stones[i] = i < stop.Stones.Length ? stop.Stones[i].transform.position : Vector3.down * Everywhere;
        Shader.SetGlobalVectorArray(StonesInWater, _stones);

        if (_water != null)
            StopCoroutine(_water);
        ShowLake(IsEvening ? _fullLake : NoLake);
        ShowRiver(IsEvening || stop.IsSolved ? Everywhere : Dry);
        if (IsEvening)
            ShowEvening(1);
    }

    /// <summary>This land can't turn to the player, so the player turns. They don't notice, because it is dark.</summary>
    public void FaceStop() => _playerRig.Face(_here.transform.forward);

    private void FaceStop(Vector3 ground) => FaceStop();

    /// <summary>The river runs again, past the player.</summary>
    public Coroutine BringRiver() => Flood(RunRiver());

    /// <summary>The river fills the lake, and meanwhile evening falls.</summary>
    public Coroutine FillLake() => Flood(RiseLake());

    private Coroutine Flood(IEnumerator water)
    {
        if (_water != null)
            StopCoroutine(_water);
        _rushSound.transform.position = _here.transform.position;
        _rushSound.Play();
        return _water = StartCoroutine(water);
    }

    private IEnumerator RunRiver()
    {
        var start = Mathf.Max(_riverStart + 1, _here.Along - RiverBehind);
        for (var time = 0f; time < RiverDuration; time += Time.deltaTime)
        {
            ShowRiver(Mathf.Lerp(start, _here.Along + RiverAhead, time / RiverDuration));
            yield return null;
        }

        ShowRiver(Everywhere);
    }

    private IEnumerator RiseLake()
    {
        // Also when the player leaves before it is full
        IsEvening = true;
        for (var time = 0f; time < LakeDuration; time += Time.deltaTime)
        {
            var passed = time / LakeDuration;
            ShowLake(Mathf.Lerp(LowestLake, _fullLake, 1 - Mathf.Pow(1 - passed, 1.8f)));
            ShowRiver(Mathf.Lerp(_here.Along - RiverBeforeLake, _here.Along + RiverInLake, passed * 1.6f));
            ShowEvening(Mathf.SmoothStep(0, 1, (passed - DuskStart) / (1 - DuskStart)));
            yield return null;
        }

        ShowLake(_fullLake);
        ShowRiver(Everywhere);
        ShowEvening(1);
    }

    private void ShowRiver(float front)
    {
        _front = front;
        _river.enabled = front > _riverStart;
        Shader.SetGlobalFloat(RiverFront, front);
    }

    private void ShowLake(float level)
    {
        _lake.enabled = level > NoLake;
        Shader.SetGlobalFloat(LakeLevel, level);
    }

    private void ShowEvening(float passed)
    {
        Shader.SetGlobalFloat(Evening, passed);
        Shader.SetGlobalVector(AirColor, Vector4.Lerp(DayAir, EveningAir, passed));
        Shader.SetGlobalVector(AirToSun, Vector4.Lerp(DayAirToSun, EveningAirToSun, passed));
        _sun.color = Color.Lerp(_dayColor, _eveningSun.color, passed);
        _sun.intensity = Mathf.Lerp(_dayIntensity, _eveningSun.intensity, passed);
        _sun.transform.rotation = Quaternion.Slerp(_dayTurn, _eveningSun.transform.rotation, passed);
        _around.ShowEvening(passed);
    }

    private void Update()
    {
        var hearsWater = _front >= _here.Along;
        _volume = Mathf.MoveTowards(_volume, hearsWater ? WaterVolume : 0, Time.deltaTime * WaterVolume / WaterFade);
        _waterSound.volume = _volume;
        if (_volume > 0 && !_waterSound.isPlaying)
            _waterSound.Play();
        else if (_volume <= 0 && _waterSound.isPlaying)
            _waterSound.Stop();
        _waterSound.transform.position = _here.Water.position;
    }

    /// <summary>The stop that belongs to a landmark.</summary>
    public CraterStop StopOf(LandmarkView landmark) => _stops.Single(stop => stop.Landmark == landmark);
}
