using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// A spacecraft with a dish that is the roof of an umbrella: it flies to the end of the pole and then moves along with that.
/// The real Cassini did the same: when it went through the rings, its dish went first, as a shield. What falls on the dish
/// stays in it as snow. On its own it moves the whole spacecraft, and its text file does the rest.
/// Moves after the umbrella.
/// </summary>
public class DishShelterView : MonoBehaviour
{
    // How high it goes on the way, for every metre and at most
    private const float ArcSlope = .35f;
    private const float ArcHeight = .6f;

    // Of the snow in the dish: how large it is when there is only a little, and how fast it grows
    private const float LeastSnow = .22f;
    private const float SnowSpeed = 5;
    /// <summary>How deep the dish is, in metres.</summary>
    private const float Depth = .118f;
    // Where the powder flies up: this far from the middle at most, and in front of the dish. In metres
    private const float BurstAside = .2f;
    private const float BurstHeight = .06f;

    // When the snow slides out, in seconds. And how far it goes down the dish and out of it before it falls, in metres
    private const float SlideDuration = .45f;
    private const float SlideLength = .5f;
    private const float SlideHeight = .05f;
    private const float FallDuration = .42f;
    /// <summary>It slides together: to the side, down the dish, and out of it. Of how large it was.</summary>
    private static readonly Vector3 HeapSize = new(.62f, .46f, 1.35f);

    [SerializeField, Tooltip("At the back, where the pole comes. Z goes to the front of the dish. It doesn't move with a mood")]
    private Transform _tail;

    [SerializeField, Tooltip("The middle of the dish, where that is deepest. Z goes out of it. It moves along with the dish")]
    private Transform _dish;

    [SerializeField, Tooltip("From the middle to the edge, in metres")]
    private float _radius = .5f;

    [SerializeField, Tooltip("In the dish, as large as when that is full. Z goes out of the dish")]
    private Transform _snow;

    [SerializeField, Tooltip("When something breaks on the dish")]
    private ParticleSystem _powder;

    [SerializeField]
    private AudioSource _flySound;

    [SerializeField, Tooltip("When all snow slides out")]
    private AudioSource _slideSound;

    /// <summary>Null when it is home.</summary>
    private Func<Pose> _goal;
    private Pose _start;
    private float _duration;
    /// <summary>From 0 to 1.</summary>
    private float _passed;
    private bool _isGoingHome;
    private Renderer _snowSkin;
    private float _shownSnow;
    private bool _isSliding;

    public float Radius => _radius;
    public Vector3 Place => _dish.position;
    /// <summary>Out of the dish, in the world.</summary>
    public Vector3 Direction => _dish.forward;
    public bool IsThere => _passed >= 1;
    /// <summary>Where the player met it.</summary>
    public bool IsHome => _goal == null;
    /// <summary>How full the dish is, from 0 to 1.</summary>
    public float Snow { get; private set; }

    private void Awake()
    {
        _snowSkin = _snow.GetComponentInChildren<Renderer>();
        ShowSnow();
    }

    /// <summary>The player left in the middle of it.</summary>
    private void OnDisable()
    {
        StayHome();
        _isSliding = false;
        _shownSnow = Snow = 0;
        ShowSnow();
    }

    private void StayHome()
    {
        _goal = null;
        transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
    }

    /// <summary>In an arc, and after that it stays with it.</summary>
    /// <param name="goal">Can move</param>
    /// <param name="duration">In seconds</param>
    public void FlyTo(Func<Pose> goal, float duration)
    {
        _goal = goal;
        _start = new Pose(transform.position, transform.rotation);
        _duration = duration;
        _passed = 0;
        _isGoingHome = false;
        _flySound.Play();
    }

    /// <summary>Back to where the player met it.</summary>
    public void FlyHome(float duration)
    {
        FlyTo(() => new Pose(transform.parent.position, transform.parent.rotation), duration);
        _isGoingHome = true;
    }

    /// <summary>With the end of the pole between its engines, and the dish to where the pole points.</summary>
    public Pose PoseOnPole(Vector3 end, Vector3 direction)
    {
        var turn = Quaternion.LookRotation(direction, Vector3.up) * Quaternion.Inverse(_tail.localRotation);
        return new Pose(end - turn * _tail.localPosition, turn);
    }

    /// <summary>Something that went from one place to another has fallen on the dish.</summary>
    /// <param name="margin">How much larger the dish is than what the player sees, because this is not a test</param>
    public bool Catches(Vector3 from, Vector3 to, float margin)
    {
        var before = Vector3.Dot(from - Place, Direction);
        var after = Vector3.Dot(to - Place, Direction);
        if (before <= 0 || after > 0)
            return false;

        return Vector3.Distance(Vector3.Lerp(from, to, before / (before - after)), Place) < _radius * margin;
    }

    /// <param name="amount">Of a full dish</param>
    public void Fill(float amount) => Snow = Mathf.Min(1, Snow + amount);

    /// <summary>It breaks on the dish. The powder flies out over the edge, so somebody behind the dish sees it too.</summary>
    public void Burst(Vector3 place)
    {
        var aside = Vector3.ClampMagnitude(Vector3.ProjectOnPlane(place - Place, Direction), BurstAside);
        _powder.transform.SetPositionAndRotation(Place + aside + Direction * BurstHeight, Quaternion.LookRotation(Direction));
        _powder.Play();
    }

    private void LateUpdate()
    {
        if (_goal != null)
            Move();

        if (_isSliding)
            return;

        _shownSnow = Mathf.Lerp(_shownSnow, Snow, Smoothing.Step(SnowSpeed));
        ShowSnow();
    }

    private void Move()
    {
        _passed = Mathf.Min(1, _passed + Time.deltaTime / _duration);
        var part = Mathf.SmoothStep(0, 1, _passed);
        var goal = _goal();
        var height = Mathf.Min(ArcHeight, ArcSlope * Vector3.Distance(_start.position, goal.position));
        var arc = Vector3.up * (height * Mathf.Sin(part * Mathf.PI));
        transform.SetPositionAndRotation(Vector3.Lerp(_start.position, goal.position, part) + arc, Quaternion.Slerp(_start.rotation, goal.rotation, part));
        if (_isGoingHome && IsThere)
            StayHome();
    }

    // --- Snow ---

    /// <summary>The dish is a bowl, so a little snow is only in the middle, and deeper.</summary>
    private void ShowSnow()
    {
        var size = Mathf.Lerp(LeastSnow, 1, Mathf.Sqrt(_shownSnow));
        _snowSkin.enabled = _shownSnow > .01f;
        _snow.SetLocalPositionAndRotation(Vector3.forward * (Depth * size * size), Quaternion.identity);
        _snow.localScale = Vector3.one * size;
    }

    /// <summary>All snow slides out of the dish at once, down to a place. Gives back when it is there.</summary>
    /// <param name="onto">Can move</param>
    public IEnumerator TipOver(Transform onto)
    {
        _isSliding = true;
        _slideSound.Play();
        var start = _snow.localPosition;
        var size = _snow.localScale;
        var heap = Vector3.Scale(size, HeapSize);
        // Over the dish to its lowest edge
        var down = Vector3.ProjectOnPlane(_dish.InverseTransformDirection(Vector3.down), Vector3.forward).normalized;
        for (var time = 0f; time < SlideDuration; time += Time.deltaTime)
        {
            var slid = Mathf.Pow(time / SlideDuration, 2);
            _snow.localPosition = start + (down * SlideLength + Vector3.forward * (Depth + SlideHeight - start.z)) * slid;
            _snow.localScale = Vector3.Lerp(size, heap, slid);
            yield return null;
        }

        var (place, turn) = (_snow.position, _snow.rotation);
        for (var time = 0f; time < FallDuration; time += Time.deltaTime)
        {
            var fallen = Mathf.Pow(time / FallDuration, 1.6f);
            _snow.SetPositionAndRotation(Vector3.Lerp(place, onto.position, fallen), Quaternion.Slerp(turn, Quaternion.LookRotation(Vector3.up), fallen));
            yield return null;
        }

        _isSliding = false;
        _shownSnow = Snow = 0;
        ShowSnow();
    }
}
