using UnityEngine;

/// <summary>
/// Uranus as it may have been four billion years ago: it stands up straight, with a flat disk of ice and dust around it. Another world can hit it.
/// A hit at the side only makes it turn faster or slower. After a hit high or low it falls over, and everything around it goes along.
/// The object doesn't turn itself, and has the size of the planet.
/// </summary>
public class YoungUranusView : MonoBehaviour
{
    // Part of the radius, from the middle to where it was hit. Closer to the middle it stays standing
    private const float LowestTopple = .3f;

    // In seconds after the hit
    private const float FallStart = .5f;
    private const float FallDuration = 5.6f;
    private const float DiskGone = 1.4f;
    private const float WaveGone = 3.5f;
    private const float RingsStart = 6.5f;
    /// <summary>From now on nothing changes any more.</summary>
    private const float Settled = 13;
    private const float WobbleSize = .035f;

    // In degrees per second
    private const float NormalSpeed = 13;
    private const float FallenSpeed = 9;
    private const float SpeedPerSide = 26;
    private const float SlowestSpeed = 3;
    private const float SpeedChange = 1.6f;

    /// <summary>How much of the fine dust there is left between the narrow rings.</summary>
    private const float DustLeft = .10f;
    /// <summary>A film that runs back goes faster than this.</summary>
    private const float RewindDuration = 2.2f;

    private static readonly int Sun = Shader.PropertyToID("_Sun");
    private static readonly int HitPlace = Shader.PropertyToID("_Hit");
    private static readonly int Hinge = Shader.PropertyToID("_Hinge");
    private static readonly int Dust = Shader.PropertyToID("_Dust");
    private static readonly int Rings = Shader.PropertyToID("_Rings");
    private static readonly int AirColor = Shader.PropertyToID("_Color");

    [SerializeField, Tooltip("The planet itself. Its poles are above and below")]
    private Renderer _globe;

    [SerializeField, Tooltip("The light of its air, around the edge")]
    private Renderer _air;

    [SerializeField, Tooltip("Fine dust in the plane of the equator")]
    private Renderer _disk;

    [SerializeField, Tooltip("Loose lumps. They find their own way, in ThrownRing.shader")]
    private Renderer _lumps;

    [SerializeField, Tooltip("From the inner to the outer one")]
    private Transform[] _moons;

    [SerializeField, Tooltip("From the middle of the planet, in its radii")]
    private float[] _moonDistances;

    [SerializeField, Tooltip("From the planet")]
    private Vector3 _toSun = Vector3.back;

    [SerializeField, Tooltip("The north pole. It leans to the player a bit, so that they see the disk")]
    private Vector3 _axis = new(0, .914f, -.407f);

    [SerializeField, Tooltip("The north pole after a hit from above. After one from below it points to the other side")]
    private Vector3 _fallenAxis = new(-.86f, -.32f, -.40f);

    private MaterialPropertyBlock _look;
    private Vector3 _hinge = Vector3.forward;
    /// <summary>In degrees, from the old axis to the new one. 0 when it stays standing.</summary>
    private float _fall;
    private Vector3 _hit = Vector3.back;
    private Vector3 _hitOnGlobe = Vector3.back;
    /// <summary>In seconds. Below 0 it was never hit.</summary>
    private float _age = -1;
    private float _spin;
    private float _speed = NormalSpeed;
    private float _goalSpeed = NormalSpeed;
    private bool _isRewinding;
    private Color _airColor;

    /// <summary>It was hit so that it falls over, or it lies already.</summary>
    public bool HasFallen => _fall > 0;
    public bool IsSettled => _age < 0 || _age > Settled;
    public bool IsRewinding => _isRewinding;

    private Quaternion Standing => Quaternion.FromToRotation(Vector3.up, _axis);

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        _airColor = _air.sharedMaterial.GetColor(AirColor);
        Show();
    }

    /// <summary>As if nothing ever happened.</summary>
    public void Restart()
    {
        (_fall, _age, _isRewinding) = (0, -1, false);
        _speed = _goalSpeed = NormalSpeed;
        Show();
    }

    /// <summary>The time runs back until it stands up straight again.</summary>
    public void Rewind()
    {
        _age = Mathf.Min(_age, Settled);
        _isRewinding = _age >= 0;
        _goalSpeed = NormalSpeed;
    }

    /// <param name="direction">From the middle of the planet to where it was hit</param>
    /// <param name="aim">Where that was, as the player sees it: right (X) and up (Y), in radii of the planet</param>
    public void Hit(Vector3 direction, Vector2 aim)
    {
        _hit = transform.InverseTransformDirection(direction).normalized;
        _hitOnGlobe = Quaternion.Inverse(_globe.transform.localRotation) * _hit;
        _age = 0;
        if (Mathf.Abs(aim.y) < LowestTopple)
        {
            // Like a merry-go-round: a push goes along with it on one side, and stops it on the other side
            _goalSpeed = Mathf.Max(SlowestSpeed, NormalSpeed + aim.x * SpeedPerSide);
            return;
        }

        // Its top is pushed away from the player. It already turns, so like a spinning top it doesn't fall away but to the side
        var fallen = aim.y > 0 ? _fallenAxis : Vector3.Scale(_fallenAxis, new Vector3(-1, 1, 1));
        _hinge = Vector3.Cross(_axis, fallen).normalized;
        _fall = Vector3.Angle(_axis, fallen);
        _goalSpeed = FallenSpeed;
    }

    private void Update()
    {
        if (_isRewinding)
        {
            _age -= Time.deltaTime * Settled / RewindDuration;
            if (_age <= 0)
                (_fall, _age, _isRewinding) = (0, -1, false);
        }
        else if (_age >= 0)
            _age += Time.deltaTime;

        _speed = Mathf.MoveTowards(_speed, _goalSpeed, Mathf.Abs(_goalSpeed - NormalSpeed + 4) * Time.deltaTime / SpeedChange);
        _spin = Mathf.Repeat(_spin + _speed * Time.deltaTime, 360);
        Show();
    }

    private void Show()
    {
        var fallen = Quaternion.AngleAxis(_fall * FallenPart(_age, 0), _hinge) * Standing;
        // Seen from above it turns against the clock, like nearly all planets
        _globe.transform.localRotation = fallen * Quaternion.Euler(0, -_spin, 0);
        _look.Clear();
        _look.SetVector(Sun, Quaternion.Inverse(_globe.transform.localRotation) * _toSun.normalized);
        _look.SetVector(HitPlace, WithAge(_hitOnGlobe));
        _globe.SetPropertyBlock(_look);

        // The edge of the air is a perfect circle, and the planet isn't while a wave runs over it
        _look.Clear();
        _look.SetColor(AirColor, _airColor * (_age < 0 ? 1 : Mathf.SmoothStep(0, 1, Mathf.InverseLerp(WaveGone, WaveGone * 2, _age))));
        _air.SetPropertyBlock(_look);

        // The disk falls apart, and it comes back around the new equator
        var isNew = _fall > 0 && _age > DiskGone;
        _disk.transform.localRotation = isNew ? Quaternion.AngleAxis(_fall, _hinge) * Standing : Standing;
        var isBack = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(RingsStart, Settled, _age));
        var left = _age < 0 ? 1 : Mathf.SmoothStep(1, 0, _age / DiskGone);
        _look.Clear();
        _look.SetVector(Sun, Quaternion.Inverse(_disk.transform.localRotation) * _toSun.normalized);
        _look.SetFloat(Dust, isNew ? DustLeft * isBack : Mathf.Max(left, _fall > 0 ? 0 : isBack));
        _look.SetFloat(Rings, isNew ? isBack : 0);
        _disk.SetPropertyBlock(_look);

        _look.Clear();
        _look.SetVector(Hinge, new Vector4(_hinge.x, _hinge.y, _hinge.z, _fall * Mathf.Deg2Rad));
        _look.SetVector(HitPlace, WithAge(_hit));
        _lumps.SetPropertyBlock(_look);

        for (var i = 0; i < _moons.Length; i++)
        {
            // The further away, the slower it goes round and the later it goes along
            var round = 70 * i + Time.time * 22 / Mathf.Pow(_moonDistances[i], 1.5f) * 4;
            var way = Quaternion.AngleAxis(_fall * FallenPart(_age, 1.2f + i * .9f), _hinge) * Standing;
            _moons[i].localPosition = way * Quaternion.Euler(0, -round, 0) * Vector3.right * _moonDistances[i];
        }
    }

    private Vector4 WithAge(Vector3 place) => new(place.x, place.y, place.z, _age);

    /// <summary>From 0 to 1. It rocks a bit before it lies still.</summary>
    private static float FallenPart(float age, float delay)
    {
        var passed = Mathf.Clamp01((age - FallStart - delay) / FallDuration);
        var after = Mathf.Max(0, age - FallStart - delay - FallDuration * .8f);
        return Mathf.SmoothStep(0, 1, passed) + WobbleSize * Mathf.Sin(after * 1.5f) * Mathf.Exp(-after * .55f);
    }
}
