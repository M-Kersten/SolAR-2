using UnityEngine;

/// <summary>
/// A planet that is being born, and its orbit. It begins as a small hot ball between the dust, in front of the player. Then it
/// races around the sun, slower and slower, until it is back in the place that it has in the prefab. On the way it sweeps up
/// the dust, and that is what it grows from. It draws its orbit behind it, and that wobbles like a coin on a table, until it
/// lies flat.
/// </summary>
public class PlanetOrbit
{
    /// <summary>Higher is faster in the beginning, and slower at the end.</summary>
    private const float Braking = 2.2f;
    /// <summary>In degrees.</summary>
    private const float MaxWobble = 9;
    private const float WobbleSpeed = 1.7f;
    /// <summary>In radians per second, of the dust at a metre from the sun. Further away it is slower.</summary>
    public const float DustSpeed = 1.2f;
    private const float DustSlowing = .9f;

    private const float SizeAtBirth = .3f;
    private const float BirthDuration = .22f;
    /// <summary>In metres from the eyes of the player. A planet that comes closer is smaller for a moment.</summary>
    private const float TooClose = .3f;
    private const float FarEnough = .9f;

    /// <summary>The tail is where the planet was so many seconds ago.</summary>
    private const float TailDuration = .55f;
    private const float LongestTail = 4;

    /// <summary>From the C that the voice was recorded on, to the F of the note.</summary>
    private const float VoiceTuning = .667f;

    private readonly PlanetView _planet;
    /// <summary>What turns around the sun, with the planet and its orbit under it.</summary>
    private readonly Transform _line;
    private readonly OrbitLine _orbit;
    private readonly AudioSource _note;
    private readonly AudioSource _voice;
    private readonly Quaternion _restTurn;
    /// <summary>Around the sun, to the right as seen from above, in radians.</summary>
    private readonly float _restAngle;
    private readonly float _wobbleSide;
    /// <summary>How far it still goes, from its birth on, in radians.</summary>
    private float _way;
    private float _age;
    private float _angleAtBirth;
    /// <summary>The dust stands still for this planet when all of it has been swept up.</summary>
    private float _dustTurn;
    private float _dustTurnAtBirth;
    private float _tail;

    public PlanetName Name => _planet.PlanetName;
    public Transform Place => _planet.transform;
    /// <summary>In metres.</summary>
    public float Radius { get; }
    /// <summary>Of the planet itself, in metres. The planet models all have a radius of 1.</summary>
    public float PlanetRadius { get; }
    /// <summary>In seconds after the sun starts to shine.</summary>
    public float BornAt { get; private set; }

    /// <summary>What StarDust.shader needs to know: where it is, and how far it has come.</summary>
    public Vector4 ForDust { get; private set; }
    /// <summary>The size of the orbit, where the planet was born between the dust, how much of its way is one round, and how
    /// far the dust has turned.</summary>
    public Vector4 RingForDust => new(Radius, _angleAtBirth - _dustTurnAtBirth, Mathf.Min(1, 2 * Mathf.PI / _way), _dustTurn);
    /// <summary>How much the orbit goes up along X and Z, how hot the planet is, and how long its tail.</summary>
    public Vector4 TiltForDust { get; private set; }

    /// <param name="planet">Next to the line of its orbit</param>
    /// <param name="note">Moves along with the planet</param>
    /// <param name="voice">A loop, that moves along too</param>
    public PlanetOrbit(PlanetView planet, AudioSource note, AudioSource voice, float wobbleSide)
    {
        _planet = planet;
        _note = note;
        _voice = voice;
        _line = planet.transform.parent;
        _orbit = _line.GetComponentInChildren<OrbitLine>(true);
        _restTurn = _line.localRotation;
        _wobbleSide = wobbleSide;

        var place = _restTurn * planet.transform.localPosition;
        Radius = place.magnitude;
        PlanetRadius = planet.transform.localScale.x;
        _restAngle = Mathf.Atan2(place.x, place.z);
        _way = 2 * Mathf.PI;
    }

    /// <summary>It is not there yet.</summary>
    /// <param name="angle">Where it is going to be born, around the sun in radians</param>
    /// <param name="rounds">It goes around at least so many times</param>
    /// <param name="bornAt">In seconds after the sun starts to shine</param>
    public void Begin(float angle, float rounds, float bornAt)
    {
        BornAt = bornAt;
        _way = Mathf.Repeat(angle - _restAngle, 2 * Mathf.PI);
        _way += Mathf.Ceil(Mathf.Max(0, rounds - _way / (2 * Mathf.PI))) * 2 * Mathf.PI;
        _angleAtBirth = _restAngle + _way;
        _dustTurn = 0;
        _dustTurnAtBirth = 0;
        _age = 0;
        _note.pitch = PlanetSoundView.PitchOf(Name);
        _voice.pitch = _note.pitch * VoiceTuning;
    }

    /// <summary>Its note, one time.</summary>
    public void Sing(float volume) => _note.PlayOneShot(_note.clip, volume);

    /// <summary>The same note, for as long as the planet is on its way.</summary>
    /// <param name="volume">0 is silent</param>
    public void Hold(float volume)
    {
        _voice.volume = volume;
        if (volume > 0 && !_voice.isPlaying)
            _voice.Play();
        else if (volume <= 0 && _voice.isPlaying)
            _voice.Stop();
    }

    /// <param name="time">In seconds after the sun starts to shine</param>
    /// <param name="restAt">Then all planets are in their place</param>
    /// <param name="spin">How fast the dust turns, where 1 is normal</param>
    public void Move(float time, float restAt, float deltaTime, float spin, Vector3 eyes)
    {
        _age = Mathf.InverseLerp(BornAt, restAt, time);
        // All planets go around in the same direction, to the left as seen from above the north pole of the sun
        var left = Mathf.Pow(1 - _age, Braking);
        var turn = Quaternion.AngleAxis(_way * left * Mathf.Rad2Deg, Vector3.up);
        var wobble = Quaternion.AngleAxis(MaxWobble * Wobble(_age), Quaternion.AngleAxis(_wobbleSide + time * WobbleSpeed * Mathf.Rad2Deg, Vector3.up) * Vector3.forward);
        _line.localRotation = wobble * turn * _restTurn;

        _dustTurn -= DustSpeed * Mathf.Pow(Radius, -DustSlowing) * spin * left * deltaTime;
        if (time < BornAt)
            _dustTurnAtBirth = _dustTurn;

        var speed = _way * Braking * Mathf.Pow(1 - _age, Braking - 1) / (restAt - BornAt);
        _tail = time < BornAt ? 0 : Mathf.Min(speed * TailDuration, LongestTail, _way * (1 - left));

        var place = _line.localRotation * _planet.transform.localPosition;
        ForDust = new Vector4(place.x, place.y, place.z, time < BornAt ? 0 : 1 - left);
        var up = wobble * Vector3.up;
        TiltForDust = new Vector4(-up.x / up.y, -up.z / up.y, time < BornAt ? 0 : Mathf.Pow(left, .8f), _tail);

        _planet.Grow(SizeAt(time) * Room(eyes));
        _planet.Ball.Heat = TiltForDust.z;
        _orbit.Drawn = time < BornAt ? 0 : Mathf.Min(1, _way * (1 - left) / (2 * Mathf.PI));
    }

    /// <summary>Everything as it is in the prefab.</summary>
    public void Rest()
    {
        _line.localRotation = _restTurn;
        _planet.Grow(1);
        _planet.Ball.Heat = 0;
        _orbit.Drawn = 1;
    }

    private float SizeAt(float time)
    {
        if (time < BornAt)
            return 0;

        var birth = Mathf.SmoothStep(0, 1, (time - BornAt) / BirthDuration);
        return birth * Mathf.Lerp(SizeAtBirth, 1, 1 - Mathf.Pow(1 - _age, Braking));
    }

    /// <summary>Less when the planet flies past the face of the player.</summary>
    private float Room(Vector3 eyes)
    {
        var distance = Vector3.Distance(eyes, _planet.transform.position);
        return _age >= 1 ? 1 : Mathf.SmoothStep(0, 1, Mathf.InverseLerp(TooClose, FarEnough, distance));
    }

    /// <summary>Nothing at the birth and nothing at the end, and most of it soon after the birth.</summary>
    private static float Wobble(float age) => 6.75f * age * (1 - age) * (1 - age);
}
