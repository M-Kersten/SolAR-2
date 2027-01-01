using UnityEngine;

/// <summary>
/// One of the larger pieces of ice that fall from the rings. First there is only a light that comes and goes, high up in the
/// bright ring, so the player sees where it comes from. Then it falls in a curve, with a tail of powder. It never goes to the
/// player, but past them to the robot. The game decides who gets it.
/// </summary>
public class IceLumpView : MonoBehaviour
{
    private const float TwinkleDuration = 1.1f;
    /// <summary>For every metre that it is away.</summary>
    private const float TwinkleSize = .075f;
    // How many times as large as the model. Far away it would be smaller than a star, so there it is larger
    private const float SizeNearby = 1.6f;
    private const float SizeFarAway = 3.6f;
    private const float FarAway = 26;
    private const float GrowDuration = .5f;
    /// <summary>In seconds before it is at the dish. Then the clip is loudest when it gets there.</summary>
    private const float WhistleBefore = 1.27f;
    /// <summary>How fast it goes to another place than it was going to.</summary>
    private const float DrawSpeed = 6;
    // Higher for one that is almost there
    private static readonly Vector2 Pitches = new(.75f, 1.35f);

    [SerializeField, Tooltip("They look different, and only one of them falls")]
    private Renderer[] _shapes;

    [SerializeField, Tooltip("A round light, one metre wide")]
    private Renderer _light;

    [SerializeField, Tooltip("Powder that stays behind")]
    private ParticleSystem _tail;

    [SerializeField]
    private AudioSource _fallSound;

    [SerializeField]
    private AudioSource _twinkleSound;

    private Transform _head;
    private Vector3 _start;
    private Vector3 _bend;
    private Vector3 _dish;
    private Transform _goal;
    private Vector3 _axis;
    private float _duration;
    private float _restDuration;
    private float _time;
    private float _loudest;

    public bool IsFalling { get; private set; }
    public Vector3 Place => transform.position;
    /// <summary>In the frame before this one.</summary>
    public Vector3 LastPlace { get; private set; }
    /// <summary>How far it is on its way to the dish, from 0 to 1. Above that it goes past it.</summary>
    public float Fallen => Mathf.Max(0, _time - TwinkleDuration) / _duration;
    /// <summary>Nobody caught it.</summary>
    public bool IsOver => _time >= TwinkleDuration + _duration + _restDuration;

    private void Awake()
    {
        _head = App.Get<PlayerRig>().Camera.transform;
        _loudest = _fallSound.volume;
        Vanish();
    }

    private void OnDisable() => Vanish();

    /// <param name="start">In the ring</param>
    /// <param name="bend">What pulls the curve</param>
    /// <param name="dish">Where the player can catch it</param>
    /// <param name="goal">Who gets it when they don't</param>
    /// <param name="duration">In seconds, until it is at the dish</param>
    /// <param name="shape">Which one it looks like</param>
    /// <param name="pitch">Of the note that it sings high up in the ring</param>
    public void Fall(Vector3 start, Vector3 bend, Vector3 dish, Transform goal, float duration, int shape, float pitch)
    {
        (_start, _bend, _dish, _goal, _duration) = (start, bend, dish, goal, duration);
        // It goes on just as fast
        _restDuration = duration * Vector3.Distance(dish, goal.position) / (2 * Vector3.Distance(bend, dish));
        _axis = Random.onUnitSphere;
        _time = 0;
        transform.position = LastPlace = start;
        for (var i = 0; i < _shapes.Length; i++)
            _shapes[i].enabled = i == shape % _shapes.Length;
        _light.enabled = true;
        IsFalling = true;
        _twinkleSound.pitch = pitch;
        _twinkleSound.Play();
        Show();
    }

    /// <summary>For every frame in which the game goes on.</summary>
    public void Move()
    {
        LastPlace = Place;
        var wasFalling = _time > TwinkleDuration;
        var whistleAt = TwinkleDuration + _duration - WhistleBefore;
        var wasWhistling = _time > whistleAt;
        _time += Time.deltaTime;
        if (_time > TwinkleDuration && !wasFalling)
            LeavePowder(true);
        if (_time > whistleAt && !wasWhistling)
            _fallSound.Play();

        transform.position = Fallen < 1
            ? Vector3.Lerp(Vector3.Lerp(_start, _bend, Fallen), Vector3.Lerp(_bend, _dish, Fallen), Fallen)
            : Vector3.Lerp(_dish, _goal.position, (Fallen - 1) * _duration / _restDuration);
        transform.Rotate(_axis, 130 * Time.deltaTime, Space.World);
        Show();
    }

    /// <summary>It bends to this place, for every frame in which the dish is about in the right place.</summary>
    public void DrawTo(Vector3 place) => _dish = Vector3.Lerp(_dish, place, Smoothing.Step(DrawSpeed));

    /// <summary>The powder of its tail stays for a moment.</summary>
    public void Vanish()
    {
        IsFalling = false;
        _fallSound.Stop();
        LeavePowder(false);
        _light.enabled = false;
        foreach (var shape in _shapes)
            shape.enabled = false;
    }

    private void LeavePowder(bool leavesPowder)
    {
        var emission = _tail.emission;
        emission.enabled = leavesPowder;
    }

    private void Show()
    {
        var distance = Vector3.Distance(_head.position, Place);
        var falling = _time - TwinkleDuration;
        var twinkle = Mathf.Pow(Mathf.Sin(Mathf.Clamp01(_time / TwinkleDuration) * Mathf.PI), 2);
        // While it falls some of the light stays, until it is close by
        var glow = Mathf.Max(twinkle, Mathf.Clamp01(falling / GrowDuration) * .55f * Mathf.InverseLerp(4, 16, distance));
        _light.transform.rotation = _head.rotation;
        _light.transform.localScale = Vector3.one * (TwinkleSize * distance * glow);

        var size = Mathf.Clamp01(falling / GrowDuration) * Mathf.Lerp(SizeNearby, SizeFarAway, distance / FarAway);
        foreach (var shape in _shapes)
            shape.transform.localScale = Vector3.one * size;
        _fallSound.pitch = Mathf.Lerp(Pitches.y, Pitches.x, distance / FarAway);
        _fallSound.volume = _loudest * Mathf.Clamp01(falling / GrowDuration);
    }
}
