using UnityEngine;

/// <summary>
/// One pipe of the ship's horn. The player slides its handle up and down: the higher that is, the shorter the air above it,
/// and the higher the note. While somebody has the handle the pipe only hums. When all the wind goes through it, it calls.
/// </summary>
public class HornPipeView : MonoBehaviour
{
    /// <summary>In half notes, from the lowest place of the handle to the highest one.</summary>
    public const float Range = 16;
    /// <summary>Of the horn in the recordings, on the same scale.</summary>
    private const float RecordedNote = 9;
    private const float HalfNotes = 12;

    // Where the handle can go, in metres above the rail. The model has a slot there
    private const float Lowest = .212f;
    private const float Highest = .548f;
    private const float SlideSpeed = 12;
    /// <summary>What the player sees of the handle, from the middle of the pipe.</summary>
    private static readonly Vector3 Ball = new(0, 0, -.055f);

    private const float HumVolume = .34f;
    private const float HumSpeed = 6;
    private const float Silent = .004f;

    // While it calls, the bell swells and shakes
    private const float Swell = .06f;
    private const float ShakeAngle = 1.1f;
    private const float ShakeSpeed = 55;
    private const float FadeDuration = .35f;
    /// <summary>How long the recorded horn is blown, in seconds. After that there is only its echo.</summary>
    private const float BlownDuration = 1.6f;

    [SerializeField]
    private Transform _handle;

    [SerializeField]
    private Transform _bell;

    [SerializeField, Tooltip("In the middle of the bell, where the sound comes out")]
    private Transform _opening;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _hum;

    [SerializeField]
    private AudioSource _call;

    private Vector3 _handleInPipe;
    private Quaternion _bellTurn;
    private float _goal;
    private float _blownUntil;
    /// <summary>From 0 to 1.</summary>
    private float _blown;

    /// <summary>In half notes above the lowest one.</summary>
    public float Note { get; private set; }

    /// <summary>Somebody has the handle.</summary>
    public bool IsHumming { get; set; }

    /// <summary>In the world.</summary>
    public Vector3 Handle => _handle.TransformPoint(Ball);
    public Vector3 Opening => _opening.position;

    private float Pitch => Mathf.Pow(2, (Note - RecordedNote) / HalfNotes);

    private void Awake()
    {
        _handleInPipe = _handle.localPosition;
        _bellTurn = _bell.localRotation;
        Rest();
    }

    /// <summary>The handle is at the bottom, and there is no wind in it.</summary>
    public void Rest()
    {
        Note = _goal = 0;
        IsHumming = false;
        _blown = _blownUntil = 0;
        _hum.Stop();
        _call.Stop();
        ShowHandle();
        ShowBell();
    }

    /// <summary>The handle goes there smoothly.</summary>
    /// <param name="note">In half notes</param>
    public void Slide(float note) => _goal = Mathf.Clamp(note, 0, Range);

    /// <summary>Which note belongs to the height of a hand that is next to the pipe.</summary>
    public float NoteBeside(Vector3 place)
    {
        return (transform.InverseTransformPoint(place).y - Lowest) / (Highest - Lowest) * Range;
    }

    /// <summary>
    /// The same for who points at the pipe from further away. Only how high they point counts, so they can't miss it.
    /// </summary>
    public float NoteAlong(Vector3 origin, Vector3 direction)
    {
        var toPlayer = Vector3.ProjectOnPlane(origin - transform.position, transform.up);
        var ray = new Ray(origin, direction);
        return new Plane(toPlayer, transform.position).Raycast(ray, out var distance) ? NoteBeside(ray.GetPoint(distance)) : Note;
    }

    /// <summary>From the player to the pipe, without up and down.</summary>
    public float DistanceTo(Vector3 place) => Vector3.ProjectOnPlane(place - transform.position, transform.up).magnitude;

    /// <summary>All the wind goes through it.</summary>
    /// <param name="volume">From 0 to 1</param>
    public void Call(float volume)
    {
        _call.pitch = Pitch;
        _call.volume = volume;
        _call.Play();
        _blownUntil = Time.time + BlownDuration / Pitch;
    }

    private void Update()
    {
        Note = Mathf.Lerp(Note, _goal, Smoothing.Step(SlideSpeed));
        ShowHandle();
        Hum();

        _blown = Mathf.MoveTowards(_blown, Time.time < _blownUntil ? 1 : 0, Time.deltaTime / FadeDuration);
        ShowBell();
    }

    private void Hum()
    {
        _hum.volume = Mathf.Lerp(_hum.volume, IsHumming ? HumVolume : 0, Smoothing.Step(HumSpeed));
        _hum.pitch = Pitch;
        var isHeard = IsHumming || _hum.volume > Silent;
        if (isHeard && !_hum.isPlaying)
        {
            _hum.volume = 0;
            _hum.Play();
        }
        else if (!isHeard && _hum.isPlaying)
        {
            _hum.Stop();
        }
    }

    private void ShowHandle()
    {
        _handle.localPosition = new Vector3(_handleInPipe.x, Mathf.Lerp(Lowest, Highest, Note / Range), _handleInPipe.z);
    }

    private void ShowBell()
    {
        var shake = Mathf.Sin(Time.time * ShakeSpeed) * ShakeAngle * _blown;
        _bell.localRotation = _bellTurn * Quaternion.Euler(shake, 0, 0);
        _bell.localScale = Vector3.one * (1 + Swell * _blown);
    }
}
