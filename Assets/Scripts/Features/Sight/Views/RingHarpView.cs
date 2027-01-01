using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// The rings of Saturn from above the north pole, as a harp. The player moves their hand over them, and every ring that they pass gives a note. From then on
/// a spot of light goes round in it, as fast as the ice does there, and it sounds every time when it comes past in front. So close to the planet it is high
/// and often, and far away low and seldom. The notes fit together because the times do.
/// </summary>
public class RingHarpView : SightView
{
    // For Saturn itself, in hours. Mimas needs exactly two times as long as the ice next to the dark ring, so that gets pulled away there
    private const float MimasHours = 22.6f;
    private const float DaphnisHours = 14.25f;
    /// <summary>The time that an hour takes here.</summary>
    private const float SecondsPerHour = .5f;

    // In radii of the planet
    private const float MimasOrbit = 3.08f;
    private const float DaphnisOrbit = 2.265f;

    // In seconds
    private const float TrembleTime = 1.5f;
    private const float SpotTime = 34;
    private const float LeastBetweenPlucks = .16f;
    private const float ShortestPlay = 12;
    private const float LongestPlay = 24;
    /// <summary>Who does nothing hears how it sounds.</summary>
    private const float LongestWait = 6;
    private const float ExampleDelay = 7;
    private const float ExampleTime = 1.5f;

    private const int PlucksForChoice = 2;
    private const int EnoughPlucks = 14;

    /// <summary>In degrees around the rings, for a hand that plays.</summary>
    private const float HandReach = 36;
    /// <summary>In radii per second, for the loudest note.</summary>
    private const float FastestStroke = 5;
    private const float SoftestPluck = .45f;
    private const float PassingVolume = .5f;
    private const float MoonVolume = .55f;

    private const float PluckVibration = .28f;
    private const float PluckDuration = .035f;

    // In turns: the light goes against the clock, from the right to the far side
    private const float Front = .75f;
    private const float FarSide = .25f;

    private static readonly int Strings = Shader.PropertyToID("_Strings");
    private static readonly int Eyes = Shader.PropertyToID("_Eyes");

    [SerializeField, Tooltip("As large as the planet: 1 is its radius. Y goes to the north pole, and Z away from the player")]
    private Transform _planet;

    [SerializeField]
    private Renderer _strings;

    [SerializeField, Tooltip("From the inside to the outside")]
    private RingString[] _rings;

    [SerializeField]
    private Transform _mimas;

    [SerializeField]
    private AudioSource _mimasSound;

    [SerializeField, Tooltip("The little moon that the player surfed behind. Whoever was not there yet doesn't see it")]
    private Transform _daphnis;

    [SerializeField]
    private AudioSource _daphnisSound;

    [SerializeField, Tooltip("The gap where that moon is")]
    private LandmarkInfo _gap;

    private readonly Vector4[] _shown = new Vector4[8];
    private LandmarkModel _landmarkModel;
    private GuideController _guideController;
    private SkyPointer _pointer;
    private MaterialPropertyBlock _look;
    private Vector3 _eyes;
    private float _mimasTurn = .60f;
    private float _daphnisTurn = .5f;
    private float? _strokeAt;
    private float _here;
    private float _example = 1;
    private bool _knowsDaphnis;
    private int _plucks;

    protected override bool KeepsHandsBusy => true;
    protected override bool NeedsBeams => true;

    protected override void Awake()
    {
        base.Awake();
        _landmarkModel = App.Get<LandmarkModel>();
        _guideController = App.Get<GuideController>();
        _pointer = new SkyPointer();
        _look = new MaterialPropertyBlock();
        _knowsDaphnis = _landmarkModel.HasVisited(_gap) || App.Get<PassportModel>().HasSeen(_gap);
        _daphnis.gameObject.SetActive(_knowsDaphnis);
    }

    /// <summary>The player plays as long as they like, and the robot waits until it is enough.</summary>
    public override IEnumerator Show()
    {
        var (played, waited, heard) = (0f, 0f, _plucks);
        var first = _plucks;
        while (played < ShortestPlay || played < LongestPlay && _plucks - first < EnoughPlucks)
        {
            _guideController.GiveTime();
            yield return null;
            played += Time.deltaTime;
            waited = _plucks > heard ? 0 : waited + Time.deltaTime;
            heard = _plucks;
            if (waited < LongestWait)
                continue;

            _example = 0;
            waited = 0;
        }
    }

    public override void Restore()
    {
        base.Restore();
        foreach (var ring in _rings)
            (ring.Tremble, ring.Spot) = (0, 0);
        _strokeAt = null;
        _example = 1;
        _here = _plucks = 0;
    }

    protected override void Update()
    {
        base.Update();
        // In the clouds nobody hears it
        if (_landmarkModel.IsSailing)
            return;

        _eyes = _planet.InverseTransformPoint(PlayerRig.Camera.transform.position);
        PlayExample();
        Play();
        for (var i = 0; i < _rings.Length; i++)
            _shown[i] = GoRound(_rings[i]);
        GoRound(_mimas, _mimasSound, ref _mimasTurn, MimasOrbit, MimasHours, FarSide);
        if (_knowsDaphnis)
            GoRound(_daphnis, _daphnisSound, ref _daphnisTurn, DaphnisOrbit, DaphnisHours, Front);
        _look.SetVectorArray(Strings, _shown);
        _look.SetVector(Eyes, _eyes);
        _strings.SetPropertyBlock(_look);
    }

    /// <summary>Once from the outside to the inside, for a player who doesn't know yet that it sounds.</summary>
    private void PlayExample()
    {
        var before = _here;
        _here += Time.deltaTime;
        if (before < ExampleDelay && _here >= ExampleDelay && _plucks == 0)
            _example = 0;
        if (_example >= 1)
            return;

        var last = _example;
        _example = Mathf.Min(1, _example + Time.deltaTime / ExampleTime);
        for (var i = 0; i < _rings.Length; i++)
        {
            var when = 1 - (i + .5f) / _rings.Length;
            if (last < when && _example >= when)
                Pluck(_rings[i], Front - .04f, SoftestPluck);
        }
    }

    /// <summary>Every ring that the hand passes gives a note.</summary>
    private void Play()
    {
        // The hand turns a page of the passport
        if (IsReading)
        {
            _strokeAt = null;
            return;
        }

        var middle = _planet.TransformDirection(new Vector3(0, 0, -1.7f) - _eyes);
        _pointer.Aim(middle.normalized, HandReach);
        var place = PlaceOf(_pointer.Direction);
        // Behind the planet or next to the rings. When it comes back that is a new stroke
        if (place == null)
        {
            _strokeAt = null;
            return;
        }

        var (away, turn) = place.Value;
        var last = _strokeAt;
        _strokeAt = away;
        if (last == null || Time.deltaTime <= 0)
            return;

        var speed = Mathf.Abs(away - last.Value) / Time.deltaTime;
        foreach (var ring in _rings)
        {
            if (last < ring.Away == away < ring.Away || Time.time - ring.PluckedAt < LeastBetweenPlucks)
                continue;

            Pluck(ring, turn, Mathf.Lerp(SoftestPluck, 1, speed / FastestStroke));
            _plucks++;
            if (_pointer.Hand != null)
                _pointer.Hand.Vibrate(PluckVibration, PluckDuration);
            if (_plucks >= PlucksForChoice)
                ButtonOf(0).Choose();
        }
    }

    /// <summary>How far from the middle of the planet the player points, and where along the ring. Null when they don't point at the rings.</summary>
    private (float Away, float Turn)? PlaceOf(Vector3? direction)
    {
        if (direction == null)
            return null;

        var way = _planet.InverseTransformDirection(direction.Value);
        if (way.y >= -.01f)
            return null;

        var place = _eyes - way * (_eyes.y / way.y);
        var away = new Vector2(place.x, place.z).magnitude;
        var isHidden = place.z > 0 && Vector3.Cross(_eyes, way.normalized).magnitude < 1;
        return isHidden || away > _rings[^1].Away + .5f ? null : (away, Mathf.Repeat(Mathf.Atan2(place.z, place.x) / (2 * Mathf.PI), 1));
    }

    private void Pluck(RingString ring, float turn, float strength)
    {
        ring.PluckedAt = Time.time;
        ring.Tremble = Mathf.Max(ring.Tremble, strength);
        ring.Spot = 1;
        ring.Turn = turn;
        Sound(ring.Sound, strength);
    }

    private Vector4 GoRound(RingString ring)
    {
        ring.Tremble = Mathf.MoveTowards(ring.Tremble, 0, Time.deltaTime / TrembleTime);
        if (ring.Spot > 0)
        {
            ring.Spot = Mathf.MoveTowards(ring.Spot, 0, Time.deltaTime / SpotTime);
            if (Passes(ref ring.Turn, ring.Hours, Front) && Time.time - ring.PluckedAt > LeastBetweenPlucks)
            {
                Sound(ring.Sound, PassingVolume * Mathf.Sqrt(ring.Spot));
                ring.Tremble = Mathf.Max(ring.Tremble, .3f * ring.Spot);
            }
        }

        // It doesn't jump into view
        return new Vector4(Mathf.SmoothStep(0, 1, ring.Tremble), Mathf.Min(1, 2 * ring.Spot), ring.Turn);
    }

    private void GoRound(Transform moon, AudioSource sound, ref float turn, float away, float hours, float soundsAt)
    {
        if (Passes(ref turn, hours, soundsAt))
            Sound(sound, MoonVolume);
        var angle = turn * 2 * Mathf.PI;
        moon.localPosition = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle)) * away;
    }

    /// <returns>Whether it comes past that point right now.</returns>
    private static bool Passes(ref float turn, float hours, float point)
    {
        var step = Time.deltaTime / (hours * SecondsPerHour);
        var toGo = Mathf.Repeat(point - turn, 1);
        turn = Mathf.Repeat(turn + step, 1);
        return toGo > 0 && toGo <= step;
    }

    /// <summary>Not through a lesson.</summary>
    private void Sound(AudioSource sound, float strength)
    {
        if (!IsReading)
            sound.PlayOneShot(sound.clip, strength);
    }

    /// <summary>One of the rings, as a string.</summary>
    [Serializable]
    private class RingString
    {
        [Tooltip("From the middle of the planet, in radii of it")]
        public float Away;
        [Tooltip("That the ice needs for one round")]
        public float Hours;
        public AudioSource Sound;

        [NonSerialized]
        public float Tremble;
        /// <summary>How bright the spot of light is.</summary>
        [NonSerialized]
        public float Spot;
        /// <summary>Where that is.</summary>
        [NonSerialized]
        public float Turn;
        [NonSerialized]
        public float PluckedAt = -1;
    }
}
